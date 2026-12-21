# Teacher Execution: status and handover

[Teacher Execution research and decisions](RESEARCH.md) covers the six-day replay, experimental stops and next tests. Update it after each research round.

19 December 2026 · Dev only · reader watch-only · **trader built: paper by default, real orders behind `TE_MODE=real`**

> **Resume from [RESUME.md](RESUME.md)**: the latest rules, state and next steps.

This is the single place to resume from. The design and contracts are in [README.md](README.md). The next stage is in [NEXT_PHASE.md](NEXT_PHASE.md).

## What it does today

The program reads the teacher's Telegram channel, **𝐙𝐞𝐫𝐨 𝐇𝐞𝐫𝐨 𝐏𝐫𝐞𝐦𝐢𝐮𝐦** (id `-1002614416699`), through the partner's own Telegram account. It turns every post into one of three outcomes:

| Outcome | Meaning | Owner is notified |
|---|---|---|
| ✅ ENTRY_CANDIDATE | A complete, consistent buy call: option, entry price or range, targets, stop and expiry | Yes: in the Teacher group once `TEACHER_CHAT_ID` is set (the reader picks it up on its next restart), otherwise the Sentinel bot chat. Marked 🧪 |
| ⏸ HOLD | Looks like a call or an instruction, but something is wrong or unsupported. The reason is shown | Yes |
| · NO_ACTION | Price ticks ("95😞"), promotions, greetings, images, "target done" chatter | No |

The reading is fixed rules only, with no AI anywhere. The reader itself has no broker code. **The trader** (`teacher_trader.py`, 19 Dec) trades the reader's admitted calls by the owner's rules: on paper by default, or with real orders on the owner's Zerodha account when `TE_MODE=real`. See "The trader" below.

## Pieces (all in `python-engine/`)

| File | Role |
|---|---|
| `teacher_parser.py` | Pure rule parser: text in, fields and reasons out. `PARSER_VERSION teacher-parser-1` |
| `teacher_observer.py` | SQLite ledger (`te_*` tables), links, duplicate and edit handling, policy gates, `replay` CLI |
| `teacher_userclient.py` | Telethon reader logged in as the partner: `login`, `chats`, `run` and `history`. The chosen source |
| `teacher_telegram.py` | Optional Bot API reader (kept as a fallback). Shared `describe()` and `read_setting()` |
| `teacher_trade.py` | Owner's trade rules as a pure state machine: entry band, stop bump, target ladder, profit lock, one trade per message |
| `teacher_service.py` | Always-on supervisor for the reader or the trader (`--program`; Windows tasks `scripts/teacher_reader_task.ps1`, `scripts/teacher_trader_task.ps1`) |
| `teacher_trader.py` | The trader: reads admitted calls from the ledger (read only), one `TeacherTrade` per call, paper or real, group notices and Exit / Keep buttons, restart recovery, daily report. `run`, `status`, `check` |
| `teacher_broker.py` | `PaperBroker` (wallet, fills at ask / bid) and `KiteBroker` (real limit and stop-loss orders, tag-based recovery, never sells more than held); Zerodha options charges |
| `teacher_kite.py` | Kite access read-only from Production (API key, static-IP order proxy, read relay, today's token from the container), REST calls, instrument lookup, the trader's own WebSocket |
| `teacher_bot.py` | The Teacher group bot (`TEACHER_BOT_TOKEN`): send, edit, button presses from the one group only. `find-chat`, `test` |
| `tests/test_teacher_execution.py`, `test_teacher_trade.py`, `test_teacher_service.py`, `test_teacher_trader.py` | 356 tests, all passing on Dev `winvenv` Python 3.11.9 |
| `requirements-teacher.txt` | `telethon==1.46.0`. Installed in Dev `winvenv` only, kept out of the engine image |

## Rules the owner approved (all in `TeacherPolicy`, each switchable)

- **Underlyings.** NIFTY and SENSEX are followed. Others are held.
- **Expiry.** A tip-card tag `#22_DEC` is the expiry, as confirmed by the weekdays: NIFTY Tuesday, SENSEX Thursday. With no tag, the nearest expiry is used. It is resolved at order time.
- **A call without "Buy"** counts as a buy (the tip-card format) only when it has a contract, an introduced price (`@`, FROM or AT), targets and SL.
- **"Buy again"** is an ordinary call. It is held only while a call on the same option is open that day.
- **A stop written as a bare number**, alone on the last line ("Target 90,105+\n65"), is read as the stop. Anywhere else it is held.
- **Ignored chatter.** These are ignored, not held: "ALL TARGET DONE", "Keep buying near 80", "Go fresh with ce" and similar. A post that still has targets or a stop is held.
- **Typo guards.** A target above 10× the entry, or an entry above ₹3,000, is held. Real examples: "Target 110127+", "Target 100,1115+".
- **Always held.** A second call on an option already called that day. A post with an unknown word on a call. A post outside 09:15–15:30 IST. A message more than 30 s old when received. An edit that changes a call. Exit, trail, cancel or wait instructions.

## Evidence

- **30 owner-saved calls.** 30 of 30 read exactly.
- **Owner's live test in the "Teacher" test group** (`-5305933996`). Junk was ignored, incomplete calls and a stop change were held, and a restart re-read history as duplicates.
- **60 days of the real channel** (22 Oct – 18 Dec 2026, 5,161 messages). Run with `history --days 60`, then cross-checked by an independent second reader:
  - **316 buys admitted. All 316 are correct**: 308 match the second reader, 3 differ only in "04" vs "4", and 5 are formats the second reader lacks, checked by hand.
  - **0 wrong buys and 0 missed calls.** No ignored message holds a call.
  - **Held calls.**
    - 82 are later calls on an option already called that day. They will be admitted once positions are tracked (next phase).
    - About 16 are real teacher typos, correctly held: "14//150", "180 200 150", "#01_DES", "#09_NOV" posted on 11 Nov, "110//15", a target equal to the entry, and others.
    - A few are posts after 15:30, or carry an extra word ("Risky", a promo line).
- **The teacher edits almost every call.** 381 of 405 calls, with a median of about 2 minutes after posting. 310 were within 10 minutes and 22 after an hour. Telegram keeps no old versions, so what the edits change is still unknown. The live reader now stores each version's text (`--store-text`) to find out.
- **Reposted calls.** Twice a call was reposted with the same price on a different strike minutes apart (26050 CE, then 26000 CE, both @95). The next phase's live price check must catch this.

## How to run

All commands run from `python-engine\` with `winvenv\Scripts\python.exe`. Settings live in `python-engine\.env` (git-ignored) and are never printed.

- `TEACHER_TG_API_ID` and `TEACHER_TG_API_HASH`: the partner's app from my.telegram.org.
- `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`: the existing Sentinel bot. It is used for `sendMessage` only.

```
teacher_userclient.py login                              # partner, once (done 18 Dec)
teacher_userclient.py chats --search premium             # styled names are matched
teacher_userclient.py run --chat-id -1002614416699 --store-text        # live, watch-only
teacher_userclient.py run --chat-id -5305933996 --any-time             # test group, any hour
teacher_userclient.py history --chat-id -1002614416699 --days 60 --out <file outside repo>
```

**Switching the group** means changing `--chat-id`. Nothing is hard-coded.

**Files on this PC.**

- **Login file.** `python-engine\data\teacher_partner.session` gives **full access to the partner's Telegram account**. It is git-ignored (`*.session`). The partner can end it from Telegram > Settings > Devices.
- **Live ledger.** `python-engine\data\teacher_execution.db`, git-ignored (`*.db`).

**Running now.** The live reader runs as the Windows scheduled task **"Teacher Reader (watch-only)"**, installed 18 Dec.

- It starts at log-on, runs with no window and has no stored password.
- `teacher_service.py` restarts the reader if it stops: after 1 minute at first, doubling up to 30 minutes. The owner gets a message in the Sentinel chat (at most one every 30 minutes).
- The reader saves each version's text (`--store-text`) so we can see what the teacher's edits change.
- The log is `python-engine\data\teacher_reader.log`.
- Manage it with `powershell -File scripts\teacher_reader_task.ps1 status|install|remove`. `remove` also stops the reader.
- The PC must be logged in and awake during market hours.

**Trade rules.** The owner's rules are built and tested in `teacher_trade.py`, final as revised on 18 Dec:

- **Buying:** called price to +5, otherwise the message is ignored.
- **Locks:** a profit lock of +3 → +1, the target ladder at target − 3, and a peak trail of 5 points.
- **Limits:** 1 lot, at most 2 trades at once, a 15:00 entry cutoff and a 15:15 square-off. On the option's own expiry day, new buys stop at 14:30 and open trades retain their usual exits. A Rs 5,000 net daily loss stops new trades.
- **Teacher exits:** `teacher_exit()` is the hook; the approval flow (30 s auto-exit only when tagged to our trade) is in NEXT_PHASE.
- It is pure, with no broker code. The rules are listed in [NEXT_PHASE.md](NEXT_PHASE.md#owners-trade-rules-decided-18-dec-2026-and-where-they-live). The trader (below) drives it.

## The trader (built 19 Dec 2026)

**Owner's request (19 Dec):** a real trader and a paper trader, chosen by one setting. The paper wallet is Rs 15,000. Real uses the money Zerodha shows as free that day.

**Settings** (`python-engine/.env`):

| Setting | Meaning |
|---|---|
| `TE_MODE` | `paper` (default) or `real`. After changing it, restart: `teacher_trader_task.ps1 remove`, then `install` |
| `TE_PAPER_WALLET` | Paper starting money, 15000. The wallet carries over from day to day (stored in `data/teacher_trader.db`) |
| `TE_TRADING` | `off` = no new trades. Open trades are still managed |
| `TE_PRODUCT` | Real orders: `MIS` (default; Zerodha squares off at the close if the PC is down) or `NRML` |
| `TE_APPROVAL_SEC` | 30. The Exit / Keep wait for a teacher exit tagged to our trade |
| `TE_REPEAT_CALLS` | `on`. A new call on an option already called today is traded once nothing is live in it |
| `TEACHER_BOT_TOKEN`, `TEACHER_CHAT_ID` | The Teacher group bot (@TeacherExecution_bot) and the group's id |
| `TEACHER_OWNER_IDS` | Comma-separated Telegram user ids allowed to press the group's buttons (the trader logs each presser's id; @userinfobot also tells it). Unset: anyone in the group may press Exit / Keep, and no one may answer "Not at Zerodha". `check` counts it as a problem in real mode |
| `TE_*` trade rules | As in `teacher_trade.TradeRules` (lots, band, stops, times, Rs 5,000 day loss) |

**How a call is traded.**

1. **Admission.** The reader admits the call. The trader sees it within 0.5 s.
   - It refuses calls first seen more than 60 s late.
   - It refuses a call the teacher edited before we bought.
2. **The exact option.** Found in Kite's instrument list: NIFTY on NFO, SENSEX on BFO. This gives the lot size and the real expiry.
3. **Book limits.** At most 2 live trades, one per option, and the day-loss limit.
4. **Prices.** The trader opens **its own Kite WebSocket** in full mode (last price, best bid and ask). Production's REST quote limit is untouched. Production holds one WebSocket on the key, and Kite allows 3.
5. **Buying.** When the ask is inside the band, it buys.
   - **Paper:** at the ask.
   - **Real:** a limit order at the top of the band, never a market order. Unfilled after 5 s, it is cancelled. At most 3 tries.
   - Before each buy it checks the money:
     - Paper: the wallet.
     - Real: Sentinel's own-free-cash rule (available cash minus open positions, pending buys and realised loss).
   - **Real** also refuses an option the account already holds, so it never mixes with Sentinel's positions.
6. **The stop.** **Real** also places a stop-loss order at Zerodha (SL, limit 5% below the trigger) and moves it with every stop change. It is a safety net if the PC stops. The trader's own stop still decides on every tick.
7. **Selling.**
   - **Paper:** at the bid.
   - **Real:**
     1. Cancel this call's working stop and sell orders, counting anything they already sold.
     2. Check the position Zerodha shows.
     3. Place limit sells 2%, 4% … 10% below the bid, 3 s each.
   - It never sells more than Zerodha holds. A failed sell is retried every 5 s, with an alert.
8. **Costs and results.** Net P&L uses Zerodha's options charges (Sentinel's schedule: STT 0.15% on sells; NSE 0.03553%, BSE 0.0325%; Rs 20 per executed order). Results go to `TeacherBook` for the day-loss limit.
9. **Teacher follow-ups.**
   - A tagged "Ignore", "avoid" or "don't buy" on a waiting call cancels it.
   - A tagged exit on a held trade asks Exit / Keep, and exits after 30 s with no answer.
   - Untagged exits ask, and never exit on a timeout. An untagged exit that names one of our options asks only about that one.
   - Edits and deletes are reported.
10. **Restart safety.**
    - Every step is saved.
    - A restart rebuilds the day's trades.
    - A buy whose result is unknown is settled from Zerodha's order book by its tag (`TE` + call hash + B/S/X + attempt).
    - Each order id is counted once.
    - Approvals waiting for an answer are not kept over a restart; their old buttons then do nothing.
11. **Daily report.** At 15:35 in the group: trades, net and wallet.

**Running now.** The Windows task **"Teacher Trader"** has been installed since 19 Dec 09:12 IST, in **paper** mode. Its log is `python-engine\data\teacher_trader.log`. It needs that day's Kite login, which Production makes each morning, and the PC awake.

- `winvenv\Scripts\python.exe teacher_trader.py check`: a read-only readiness check (login, order route, free cash, option lists, group).
- `teacher_trader.py status`: today's trades and the wallet.

**Audit fixes (19 Dec, after an independent audit).** Four reproduced defects were fixed, each with a test that fails on the old code:
1. **Stop-loss kept through a price gap.** A real sell cancels Zerodha's stop order only when there is a live price to sell at. If the sell still cannot finish after that, a stop order is placed again for what is held (just under the market if the price is already below the stop). The group alert says whether Zerodha's stop is in place.
2. **Day loss limit latched.** Once the day's net reaches −Rs 5,000, no new trade for the rest of the day, even if an open trade wins some back. It is saved (`halted_<mode>` in `tt_kv`) and rebuilt in closing order after a restart.
3. **Buttons are per question.** Each question has a random id, so a button from before a restart answers "This question is closed." and can never act on another trade.
4. **No stale prices.** A price older than 30 s (`FRESH_QUOTE_SEC`) is never used to sell, in paper or real. The sell waits and retries every 5 s until a live price arrives.

**Second audit fixes (19 Dec, after a second independent audit).** Five more reproduced defects were fixed, each with a test that fails on the old code (11 tests):
1. **Unclear buy.** If Zerodha's reply to an order is lost and the order can't be found by its tag, the broker raises `OrderUnclear` instead of reporting "not placed". The trader then recovers the buy: from the order list, or, if that still lags, from Zerodha's position at its buy average. If the position can't be read, it retries every 3 s and alerts.
2. **Restart between the buy and the stop order.** The stop order now goes to Zerodha before the "Bought" message (one message carries both). In real mode, every 5 s every held trade is checked for a working stop order. A missing one (never placed, lost in a restart, cancelled or rejected) is adopted if one of the call's tagged stop orders still works, else placed again at the trade's stop, at most every 30 s. The group is told, or alerted if Zerodha refuses it.
3. **A sell that breaks off.** If anything fails after the sell cancelled the stop order (e.g. a sell order's final state can't be read), the error no longer escapes: whatever is still held gets a stop order again, and the sell is retried every 5 s.
4. **Day loss lock and a restart.** The waiting calls cancelled by the lock are saved before any Telegram message. After a restart on a locked day, waiting calls are cancelled (with a group notice). `_buy` itself refuses any buy on a locked day.
5. **Stop state in alerts.** A "still held" alert reads the stop order's state at Zerodha first. It says "in place" only if the order is working, and otherwise names what happened (e.g. rejected, with Zerodha's reason).

**Third audit fixes (19 Dec, after a third independent audit).** Four more reproduced defects were fixed, each with a test that fails on the old code (7 tests). The common fix is a reconciliation every 5 s in real mode, from one read of Zerodha's order list and positions (`check_broker_stops`):
1. **No stop order on a gone position.** A sell that filled but whose reply was lost used to get a fresh stop order for 65, which could sell short. Now any re-placed stop covers only what Zerodha holds, less what this call's working sell orders will sell. The 5 s check cancels any stop order when Zerodha holds nothing, and counts the lost sell from the order list.
2. **A stop that sold while the trader was down** (its id never saved) is found by its tag in the order list and booked, never replaced.
3. **Late and partial buys.** Recovery never takes a buy from the position alone: it waits for the order in the list (up to 1 minute for an unclear one), and refuses to conclude while Zerodha holds more than the orders explain. Meanwhile the 5 s check protects what Zerodha holds. A buy that fills after the trade stopped waiting is counted and protected; if the call had ended, it is sold. Stop cover is resized when a partial buy completes.
4. **Paper trades left open.** A trade still held at the report time (15:35), with no live price to sell it, is booked at the last price seen and marked an estimate, so the wallet and the day's report are right. An earlier day's unbooked trade is booked the same way when the trader starts (last price saved every 10 s, `px_<mode>_<call>` in `tt_kv`). Real: Zerodha squares MIS off itself; one still open is reported.

**Fourth audit fixes (19 Dec, after a fourth independent audit).** Seven more reproduced defects were fixed. Each has a test that fails on the old code (11 tests), plus the permanent crash checks the auditor asked for:
1. **A stop that sells while being resized.** After the 5 s check cancels any stop order, it reads Zerodha again before placing a new one. A stop that sold during the cancel is booked, and the new stop covers only what is left (33, not 65).
2. **No second buy beside an unclear one.** A buy whose order never shows in Zerodha's order list within a minute ends the call (`buy_order_unclear`) instead of going back to waiting. A restart in the middle of a buy is treated the same way. Before any buy, a buy order for the option that is still working at Zerodha blocks it. The 5 s check cancels a working buy order of any call that is not buying.
3. **A buy that fills after the trade closed.** The trade is reopened (its result is taken back from the day's total), protected at once and sold. The day's result then counts both.
4. **Lagging Zerodha reads.** A sell cancels the stop order the trader knows by its id, even when the order list leaves it out. The 5 s check compares the position with what the order list adds up to (`held_by_orders`). The stop covers only what both agree on and is cut only beyond what either one shows. An empty position read therefore never cancels a valid stop. If the two disagree for over a minute, the owner is told.
5. **Real trades held overnight.** An earlier day's real trade is booked only once Zerodha's position shows the option is no longer held. While it is still held, or cannot be read, it stays on the books, the owner is told, and it is checked again every minute.
6. **Paper wallet paid twice.** The wallet is no longer kept as a separate number. It is the start (`paper_base` in `tt_kv`) plus the money in and out of every saved trade (`Store.money_flow`), so a fill counts exactly when its trade is saved. The old saved wallet was moved over once at start.
7. **Crash at every point (the auditor's permanent checks).** The tests run a whole trade, kill the trader at each Zerodha call (before and just after Zerodha acts) and at each save, restart it on the same files and run to the close. Two scenarios: Zerodha's stop order sells, or the trader sells at the square-off. Real must never go short, never hold more than one lot, end with nothing held and no order left, and book exactly what Zerodha filled, once. Paper must pay the wallet exactly once. The fake Zerodha lets sells go short in these tests, so a wrong sell shows up. On the old code, the paper checks found the double payment and also a crash after a buy that charged the wallet with no trade on record.

**Fifth audit fixes (19 Dec, after a fifth independent audit).** Five more reproduced defects were fixed. Each has a test that fails on the old code, plus random combined-fault days:
1. **A stop order whose reply was lost is never doubled.** If a stop order goes out and its reply is lost, the broker remembers its tag for 60 s (`UNCLEAR_STOP_SEC`). During that time no second stop order is placed for the call, also not by the profit lock or the trail. Once the order shows in the list it is adopted and moved to the trade's current stop. Any stop the 5 s check adopts is also moved to the trade's stop.
2. **An empty position read during an exit.** A sell touches nothing (the stop order stays) unless one read shows the position and the order list agreeing (`held_sure`). After cancelling the stop, it reads again before selling. If that read is not consistent, it protects again for at most what the first read showed, less what sold meanwhile (`Fill.cap`).
3. **Two teacher messages on one option.** A call that ended with its buy order unclear (`buy_order_unclear`) reserves the option. A later call on it is not bought (`an_earlier_buy_order_of_this_option_is_unclear`) until the 5 s check sees that order finished.
4. **One empty read overnight.** An earlier day's real trade is booked only after 2 consistent "nothing held" reads a minute apart (`OLD_ZERO_READS`).
5. **A crash during the 15:35 settlement.** The day is marked reported only after the leftovers are settled and the report is sent. A restart that afternoon finishes both.
6. **Found by the new random days: two stale answers agreeing on 0.** The order list lagged (empty) while the position also came back empty, and the trader booked a sale that never happened. Now an order list that leaves out any order the trader has already counted is treated as stale: by the sell (`held_sure(known=...)`) and by the 5 s check, which then changes nothing that round.
7. **Failures in combination (the auditor's recommendation).** 200 random days in the suite (4 x 50 seeds), each with 70 events: price moves, teacher calls and exits, restarts, the trader dying mid-order, lost replies, a lagging or partial order list, empty position reads, and unfilled or partial buys. Then the faults stop and the day runs to the close. Each day must never go short, never hold more than one lot, end with nothing held and no order left, and book exactly what Zerodha filled. A further 2,900 days were run once outside the suite (up to 150 events each), all clean.

**Sixth audit fixes (19 Dec, after a sixth independent audit).** Six more defects were reproduced and fixed. Each has a test that fails on `dc792e66`:
1. **Orders of unknown outcome are kept in the database (write-ahead).** Every real order's tag goes into `tt_pending` before the order is sent (`StorePending`). It is cleared only when Zerodha replies, when Zerodha clearly refuses it, when its tag shows in Zerodha's order list (every list read checks), or when the owner presses "Not at Zerodha". It is never cleared by a timer. A restart reads it back. The old 60 s memory for stop orders (`UNCLEAR_STOP_SEC`) is gone. A buy or sell order whose final state could not be read after a cancel is also recorded, with its id. (Changed by the seventh audit, item 2: a reply or sighting now only records the id, and the row is cleared once the order is finished or owned by its trade.)
2. **Nothing new on that option while an order is unclear.** Real orders on that option are refused (`OrderBlocked`): buys, stops, sells and profit-lock moves. An exit touches nothing (an unseen stop or sell may still sell). The 5 s check makes no cancel or resize. A new call on that option ends with `an_earlier_order_of_this_option_is_unclear`. This covers the exit with a lost stop reply (6.1), the restart (6.2), the unseen stop that already sold (6.3), and the sell with a lost reply (6.4). After 90 s (`UNCLEAR_ASK_SEC`) the group gets a question with two buttons, "Not at Zerodha" and "It is there", repeated every 10 min. Until it resolves, the trader's own stop and square-off cannot sell that option either. That is the price of never going short.
3. **Zerodha refuses to move the stop order (6.5).** If the order is still working at the old level, it is cancelled. Once Zerodha confirms the cancel with nothing sold, it is placed again at the new level. The 5 s check now also reads each working stop order's trigger price (`CallView.triggers`, `StopState.trigger`) and moves any that is not at the trade's stop. If that fails, it tells the group and tries again every 30 s. A stop announcement says when Zerodha's stop order is still at the old level.
4. **The report is marked sent only after Telegram confirms it (6.6).** `report()` returns True only when the bot returned a message id. Otherwise the trader tries again every minute.
5. **Tags.** The attempt part of an order tag now runs to 7 digits (`% 10_000_000`), so a tag is not repeated within a day.
6. **Tests.** 8 new deterministic tests, one per scenario plus the owner's answer after a crash before sending. The random combined-fault days now also include Zerodha refusing modifications, and the owner answers the questions truthfully. A further 1,500 days were run once outside the suite, all clean. The crash-at-every-point tests now run until 15:17 so that the questions are asked.

**Seventh audit fixes (19 Dec, after a seventh independent audit).** The auditor reproduced five more defects, three of them shorts, and asked for a design fix instead of more patches. Each has a test that fails on `c68f5f67`:
1. **One rule in front of every sell order (`KiteBroker._place`, `room_to_sell`).** Before a stop or sell order is sent, Zerodha is read fresh. The order goes out only if its quantity plus every sell order still working on that option (any tag) fits within what Zerodha holds. The holding must show in both the position and the order list. There are up to three reads, a second apart; otherwise the order is refused (`OrderBlocked`). Whatever any other code path decides, the working sell orders can no longer add up to more than is held.
2. **An order is settled only when its trade owns it (7.1, 7.2).** A reply or an order-list sighting now only records the order's id; the `tt_pending` row stays open. The row is cleared when Zerodha shows the order finished, when it is refused outright, or when its trade is saved with that order id. That last clearing happens in the same SQLite transaction as the trade save (`Store.save`), so a crash cannot leave an order both cleared and unowned. With no stop order on record, a profit lock or stop move first takes over the call's stop order already working, found by id or in the list (`_adoptable_stop`), and moves it. It never places a second one. The 5 s check also asks Zerodha by id about confirmed orders missing from a lagging list, and takes them over. A second stop order next to the trade's own is cancelled; the trade's own stop is kept.
3. **Recovery questions (7.3, 7.5).** Each new question about an order closes the earlier ones, and one answer closes the round, so an old button cannot override a newer answer. "Not at Zerodha" is refused once Zerodha shows the order. A question Telegram did not deliver is asked again after 30 s, not 10 min.
4. **Who may press (7.3).** `TEACHER_OWNER_IDS` lists the Telegram accounts allowed to press the group's buttons. Without it, anyone in the group may press Exit / Keep, but no one may answer "Not at Zerodha". `check` reports it as a problem in real mode. Each press is logged with the Telegram id.
5. **A stop is announced only as Zerodha confirms it (7.4).** After every set or move, the stop order is read back. If Zerodha cancelled or rejected it, or there is none, the same message says "NO stop order at Zerodha" and why, and a new one is placed after 30 s. If it cannot be read, the message says so. A rejected stop is now caught at once, not at the next check.
6. **A permanent test rule.** The fake Zerodha checks after every operation (place, fill, modify, cancel) that the working sell orders never exceed the holding. Every test fails if that is ever broken, even for a moment. Before, only the end of the day was checked; that is why 7.1 had passed. 5 new tests; 324 in all.

**Eighth audit fixes (19 Dec, after an eighth independent audit).** Five more defects reproduced, three of them shorts, plus a gap in the test rule. Each has a test that fails on `bb427a13`:
1. **An execution seen once is never undone by a stale answer (8.1).** Every fill the trader sees, in the order list or in one order's state, is kept for the day in `tt_seen` (order id, option, side, largest filled quantity). An order list that leaves out such an execution, or shows less filled, is stale (`KiteBroker.stale`). The sell rule (`room_to_sell`), the sell's consistency check (`held_sure`), the re-protect after a sell, and the 5 s check do not act on a stale list.
2. **Order tags never repeat (8.2).** Stop and sell orders take their number from a counter saved in SQLite before the order is sent (`new_tag`, `tt_kv order_seq_<mode>`). The old `50 + round % 50` and `round * 10 + attempt` numbers are gone. Buy orders keep the call's buy attempt, which is saved before sending.
3. **An exit decision is saved before anything is done about it (8.3).** Pressing Exit now, the 30 s auto-exit and every sell save the trade's `retry_exit` first, before the Telegram reply and before any order is cancelled. After a crash the clock retries the exit until the trade is closed.
4. **Every stop report is checked with Zerodha first (8.4, 8.5).** One check, `Trader._verify_stop`, is used for stop set and moves, placed-again or resized cover, a stop found after a restart, and the sell warnings. It reads the order back (`KiteBroker.confirm_stop`), waiting up to 3 s while Zerodha is still validating it. Only "trigger pending" or "open" counts as confirmed (`StopState.confirmed`). A rejected or cancelled stop is dropped and placed again after 30 s, and the message says NO stop order. An unconfirmed or unreadable one is reported as such.
5. **The always-on test rule now covers every fake (the auditor's finding).** The round-7 fixture skipped "strict" fakes, the ones the random days use. It no longer does. The random days also now include Zerodha's answers going back in time (an earlier order list and position served again). 6 new tests; 330 in all.

**Ninth audit fixes (19 Dec, after a ninth independent audit).** Four more defects reproduced, plus one found by the widened random days. Each has a test that fails on `d58c95f0`:
1. **Entry safety (9.1, 9.2).** Before a buy, `KiteBroker.holds_other` reads Zerodha twice, a second apart. Each read must be readable and not stale, and the position and the whole order list (any tag) must both show none of the option held, with no order on it still working. Any holding shown by either means "already held" (the call ends `account_already_holds_this_option`). An unreadable or stale read means no buy now, asked again later. A buy is never made on an answer the trader could not then protect or sell by.
2. **Ownership (9.3).** The trader manages only what its own orders bought. The 5 s check sizes the stop cover to at most that, never to the account's whole holding. If the account holds more, the group is told the rest is "not the trader's": not protected, not sold, not in its results.
3. **Accounting (9.3).** If a trade's orders sold more than they bought, only the bought quantity is booked (at the average sell price), with a warning to check Zerodha. A loss can no longer show as a profit, and the day-loss total stays right.
4. **Trigger fix that ends with no stop (9.4).** When the 5 s check cannot move a stop order and its replacement is rejected, the group is told "NO stop order at Zerodha" and why, not the old price. The trade drops the dead order and places one again after 30 s.
5. **Buy recovery with an outside purchase (found by the random days).** Recovering an unclear buy now compares Zerodha's position with its whole order list, not with the trader's own buys only. A holding bought elsewhere no longer leaves the recovery waiting forever.
6. **Wider tests.** The random days now include purchases of the same option outside the trader (they must stay untouched and unbooked), stale answers before an entry, and several trades on one option. 6 new tests; 336 in all.

**Tenth audit fixes (19 Dec, after a tenth independent audit).** Five defects about other activity in the same Zerodha account (a sale or a buy by hand, another system). Each has a test that fails on `e432bd90`:
1. **Working orders are remembered (10.1).** Every order seen working (any option, any tag) is kept in SQLite (`tt_working`) until Zerodha shows it finished. An order list that leaves one out has it read by its id and put back (`KiteBroker._whole_list`); if that read fails, the list is stale for that option and is not acted on. Before any sell order, every order the list shows working on the option is also read by its id; if one is finished or filled further, the list is older than the truth and is not used. A manual sell seen once can no longer drop out of the sell gate, so the trader never sells next to it (the account would go short when it executes).
2. **Sales outside the trader are booked at their real price (10.2).** Zerodha's whole order list is walked in fill order (`teacher_broker.ownership`). An untagged sell first takes what untagged buys hold; anything beyond that took the trader's holding. The 5 s check and every exit book those sells at their own prices ("✋ ... sold outside the trader"). The day-loss limit then counts the real loss. If a holding left Zerodha with no sale to explain it, the trade is booked as an estimate and no new trade is taken for the rest of the day (`unpriced_<mode>`, call ends `day_result_unknown`).
3. **A holding that reached zero is never taken back (10.3).** By the same walk, once a trade's holding is sold outside the trader, it is gone for good. A later outside buy of the same option is someone else's: never protected, sold or booked by the trader. This also holds when the sale and the buy both happened while the trader was not looking, and across a restart. Exits sell at most what the trade's own orders still hold (`held_sure(call_id=...)`). Re-protection covers at most that too.
4. **Every read before a buy must show the option free (10.4).** The funds read now checks the option as well (`funds(contract)` raises `AlreadyHeld`). The two ownership reads now come last, right before the order.
5. **Stale data is judged per option (10.5).** Exits, stops and the 5 s check use only the option's own orders (`stale(orders, sym)`). An unrelated option's missing order no longer blocks an exit. Entries still need the whole account to be consistent.
6. **Wider tests.** The random days now also include the owner cancelling the stops and selling by hand (filled at once, or working and filled later), an outside buy during a funds check, and another option's order dropping out of the list. Their checks now also cover: never short, flat on the trader's own orders, and every trade booked exactly as Zerodha's orders say (its own sells plus the sales by hand that took its holding, each at its own price). No result may be left unknown. 9 new tests; 345 in all. A further 1,500 days were run once outside the suite (500 of them twice as long), all clean. One earlier failure in that run was a stale answer that agreed with everything the trader had seen; the by-id check before sell orders now catches that case. Each random event by someone else is now followed by one clean read, because an old answer that agrees with everything ever seen cannot be told apart from the truth (see Known limit).

**Eleventh audit fixes (19 Dec, after an eleventh independent audit).** Three defects about others acting in the same account just as the trader acts. Each has a test that fails on `bd7b5903`:
1. **A sell by hand made larger is caught (11.1).** Before any sell order, each working order on the option is read by its id. That read must now agree with the list on side, quantity, filled, pending and cancelled quantity, not only on what filled. A manual sell modified from 65 to 130 while the list still shows 65 now blocks the sale. Before, the trader placed another 65 and the account would have gone 65 short.
2. **The last check before a sell order also checks ownership (11.2).** `_place` passes the call's tag prefix to `room_to_sell`. The same fresh read must show both: the account holds enough, less every sell working; and the call's own orders still hold enough, less its own sells working. That read then reads the order list once more and refuses if anything on the option changed in between. If the trader's 65 are sold by hand at 10 and someone buys 65 just after its earlier checks, the sell is refused. The trade is booked at 10 and the day stops. Before, it sold the other person's 65 and booked a loss of ₹253.68 instead of ₹5,771.32.
3. **Each execution counts at its own price and time (11.3).** Once a sell outside the trader has filled on an option the trader has orders on, ownership is worked out from Zerodha's trade book (`KiteRest.trades`, `/trades`), one execution at a time (`needs_fills`, `attach_fills`, `ownership`). An outside sale counts by the key "order id#trade id", so a later part of the same order is never lost. One order by hand for 130 that fills 65 at 20 (ending the trader's lot), then, after someone buys 65, 65 at 30 is booked at 20, not at the order's average of 25. That is a loss of ₹5,122.57, which stops the day. Before, the trader booked a loss of ₹4,798.19 and bought again. While the trade book does not yet show every execution, who holds what is unknown. Nothing is sold, protected or bought on it, and booking an outside sale waits up to three reads; if the price is still unknown, the day stops new entries as in round 10.
4. **Harder random days.** A second random suite has others acting between two of the trader's own Zerodha reads, landing inside a later read 1 to 10 reads on, with no clean read after. Sells by hand fill in parts at different prices, sometimes with a buy between the parts. Zerodha's answers never go back in time in that suite, and only orders the trader has seen drop out of the list; both are the known limit. 2 × 50 days are in the test suite. The fake Zerodha now keeps a trade book. A fake bug that added an order's total, instead of the new part, to the position on a later fill is fixed. 7 new tests; 352 in all. Outside the suite, a further 1,600 days were run, all clean: 700 normal (300 of them twice as long) and 900 harder (400 of them twice as long).

**Twelfth audit fixes (19 Dec, after a twelfth independent audit).** Two defects and one accounting error. Each has a test that fails on `5fcd9a2a`:
1. **The day's result is booked before any buy (12.1).** The last read before a buy (`holds_other`, kept as `last_read`) is checked for every other trade of the day, on every option. A buy waits (`Trader._unbooked`), and the 5 s check runs at once to book it, while that read shows any of these:
   - another trade's order that finished and is not booked (a stop order that sold, a sale by hand, a late buy);
   - an order of another trade that filled in part;
   - ownership of another trade's option that cannot be worked out;
   - another trade's exit under way (paper too).
   The loss limit is then checked again on the booked result. Nothing is read between that read and the order. Before, the trader bought the second option and the limit came one check too late: with ₹4,100 already lost, a stop sale at 80 took the day past ₹5,000; a sale by hand at 10 alone did too.
2. **Orders and executions are checked both ways (12.2).** An execution in Zerodha's trade book whose order the list leaves out, or more executed than the list says an order filled, means the list lags (`unexplained`). That option's ownership is then unknown. Three reads always run this check against the trade book:
   - the last check before any sell or stop order, for its option;
   - both reads before a buy, for every option the trader has orders on;
   - every 5 s check.
   On an unexplained execution, nothing is sold, protected, booked or bought until the list catches up. A trade book that lags behind the list is normal and is not counted against it, unless an outside sell needs its executions (round 11). Before, a list leaving out a sale by hand at 10 and someone's new buy let the trader sell the new 65 and book a loss of ₹253.68 instead of ₹5,771.32.
3. **Brokerage is charged per order, not per execution (12.3).** `Fill.add`, `Fill.join` and `Live.absorb_*` count each Zerodha order once, even when its parts are booked at different times. Before, one sell by hand filled in two parts paid brokerage twice: ₹23.60 too much.
4. **Random days checked against an independent model.** The random days no longer use the trader's own `ownership()` to judge it. `_model_books` keeps a separate account from the fake Zerodha's own execution history. For each trade it gives its option, quantity and value bought and sold, the orders that executed, the net and what others hold. It also tracks the day's realized net after every execution. Every trade must match it, brokerage included. In the harder days, no buy may be placed after the realized loss had reached the limit. Those days now trade a second option alongside the first, with a ₹300 loss limit so the limit is reached often (about a third of days). The old code fails them: double brokerage, and one buy placed after the day had lost ₹675.37. 4 new tests; 356 in all. A further 1,600 days were run outside the suite, all clean: 700 normal (300 of them twice as long) and 900 harder (400 of them twice as long).

**Known limit (race).** Between the gate's last read and the order reaching Zerodha (a fraction of a second), someone else's action cannot be seen. Two executions in the same second are ordered by trade id.

**Known limit (stale data).** A stale answer is recognised only when it leaves out an execution or a working order the trader has already seen, or (before a sell order) shows a working order that its own id says is finished. If Zerodha served an older order list and position that agree with each other and with everything the trader has seen, nothing could tell it apart from the truth.

**Known limit (shared account).** An order without the trader's tag cannot say whose holding it sold. The trader assumes outside sells first sell what outside buys hold, and only the rest is its own. If someone sold the trader's lot while also holding some of their own, the trader stops protecting its lot early, never the reverse. It then reports a holding "no open trade owns". Fill order comes from Zerodha's trade book (each execution's fill time) once an outside sell has filled on the option; before that, from the orders' exchange update times.

**Known limit (by design).** While Zerodha's position shows more than its order list, no stop order is placed for the difference, because the position may be the stale one and that stop could then sell short. The trader's own stop still works while the PC is on. The owner is told after 15 s of disagreement (was 60 s).

**Not yet proven live.** The trader has run only on fakes and a weekend smoke start. The first market day (Mon 21 Dec) is its first live-price day. Real mode has never placed an order: it was tested against a simulated Zerodha order book only.

## Telegram account safety (from core.telegram.org/api/terms and /obtaining_api_id)

- **Bans** are for flooding, spamming and faking views or subscribers. Accounts using unofficial clients are "put under observation".
- **What the reader does.** It reads one channel only. It never sends, forwards, reacts, marks as read, edits or deletes, which a test enforces. One process per login is enforced by a lock, because two at once can revoke the login. It obeys FloodWait. History is paged with a 1 s wait.
- **Owner and partner.** Keep the reader on this one PC. Don't repeat logins. If Telegram shows any warning, stop the reader.
- **Terms 1.5 forbids** using Telegram data for AI. So there is no AI second-checker; the backups are the owner's Buy/Skip confirmation and the live price check.

## State of the code

The work is on the branch named in the commit that added this file. It is not merged and not deployed. Production is untouched.

## G-safe-Smarter (19 Dec 2026)

The owner chose the strategy G-safe-Smarter from research Rounds 4-6 (RESEARCH.md) and asked for it to replace the classic rules in both paper and real mode.

- **Code.** `teacher_trade.py`: `TradeRules.strategy` (`TE_STRATEGY`; `from_env` defaults to `gsafe_smarter`, the dataclass default stays `classic` so the classic tests keep their meaning), `second_lot` (`TE_SECOND_LOT`), `giveback_arm` (`TE_GIVEBACK_ARM`, Rs 1,500); `TeacherTrade` chase entry, `_open_smarter` exit, `cost`/`band_high`/`chased` in the snapshot (older snapshots restore with defaults); `TeacherBook.last_loss`, `peak_net`, `gave_back`; `Quote.oi/bids/asks`, `depth_price`, `sized`. `teacher_oi.py` (new): the OI reading exactly as researched. `teacher_kite.py`: OI and 5 depth levels decoded from full-mode packets; `Instruments.chain`. `teacher_trader.py`: the chain watch (`watch_chain`, `watch_legs`; watched options are never unsubscribed), `oi_signal`, sizing and the give-back check in `_buy`, prices for the whole position from the depth, paper sales of 2 lots priced over the bid levels, costs per unit at every fill, the strategy in the start message and `check`.
- **Tests.** 381 pass (25 new: chase, exit, floor, OI exit, snapshot, book facts, settings, depth, two lots, one lot after a loss / without OI / thin depth / short money, give-back check, chain watch with OI end to end, packet decoding).
- **Replay proof.** `docs/research/simulation/teacher-risk-20261219/run_impl.py` (private) drives the Dev trader with no rule patches over the 20 recorded days: 59 of 60 day-timings equal the research to the paisa; the other is +300 (1-lot fallback instead of a skipped call).
- **Real-mode notes.** A 2-lot buy is one limit order for 2 lots; a partial fill is held and protected like any other. The money check for 2 lots uses the limit price (what Zerodha blocks), so with a small account the trader takes 1 lot more often than the research did.

