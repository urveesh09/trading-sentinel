## Teacher Execution | All on paper, the partner too | 1 January 2027

Branch claude/teacher-partner-paper on 13dbe0cc (PR 190). On the owner's word Production runs with TE_MODE=paper and TE_PARTNER_BUYS=trial since 1 January 2027, 08:53. The code change makes the partner's buys run on paper beside it, without touching their account. Real money again only on the owner's word. All Teacher tests are run before the merge (8 for the partner on paper, 6 deliberate breaks all caught); release by PR on the owner's word.

## Teacher Execution | NIFTY lock from 70%, at most two thirds of the wallet in one trade | 31 December 2026

Branch claude/teacher-lock70-wallet on 87f922e0 (PR 189), in Production since 31 December, 17:15 (PR 190, 13dbe0cc), on the owner's word. The NIFTY profit lock starts at 70% of the way to T1 instead of 80% (TE_NIFTY_LOCK_AT), not simulated on the owner's word. One trade, NIFTY or SENSEX, uses at most two thirds of the wallet: fewer lots until it fits, no buy when one lot is more (TE_WALLET_PART). Start_III on paper has both, Start_II_Old_Lock keeps the lock from 80%. See the system guide and the active plan.

## Teacher Execution | Untidy calls are read, missing posts are fetched | 30 December 2026

Branch claude/teacher-parser on a6051671. In Production since 31 December, 06:17 (PR 189, 87f922e0), on the owner's word. A second reading for calls that are written untidily (TE_READ_ALL, on by default) and a backup read that fetches every number push did not bring. Restart the Teacher Reader and the Teacher Trader after the pull. Study: docs/research/simulation/teacher-parser-20261230 (local only). See the system guide and the active plan.

## Teacher Execution | Start_I_Sensex_Expiry with four or five lots | 30 December 2026

Branch claude/teacher-sensex-five-lots on a6051671 (PR 187), for Production the same evening on the owner's word. Near SENSEX calls on the option's expiry day buy four or five lots instead of three when that day's SENSEX profit pays for what they can lose more and the trade loses at most Rs 2,700 at its first stop. From 25 points of gain the lots above three have their own stop, 8 points behind the best price, and are sold at once when it is reached or jumped over; the other three go on as before. TE_SENSEX_FIVE=off and a restart is the way back to three. See the system guide and the active plan.

## Teacher Execution | Start_I_Sensex_NonExpiry at any price | 30 December 2026

Branch claude/teacher-sensex-any-price on c8d3ce4f, in Production since 30 December, evening (PR 187) on the owner's word. The paper run Start_I_Sensex_NonExpiry buys options above 250 too; Start_I_Sensex_NonExpiry_30 and _Both keep the limit. No real order. Reason, numbers and judgement: SENSEX_NON_EXPIRY.md.

## Teacher Execution | NIFTY lock for days that are not expiry days | 30 December 2026

Branch claude/teacher-nifty-days on 0ea2fefe (PR 185), in Production since 30 December 19:05 (PR 186) on the owner's word. Not on the option's expiry day, once T1 is reached: T1 itself is held when it is less than 7 points above our price, else 85% of the way when the buy was before 10:00 (TE_OTHER_DAYS_LOCK, on by default with start_ii and start_iii). Start_III on paper has it too; Start_II_Old_Lock stays without it. See the system guide and the active plan.

## Teacher Execution | Closer NIFTY lock when the first target is close | 30 December 2026

Branch claude/teacher-close-lock, on top of PR 184, for Production the same evening on the owner's word. When T1 is less than 7 points above our price, the stop follows the best bid after T1 by at most that distance until 20 points are gained; then the roomier lock as before (TE_CLOSE_T1_LOCK, on by default with start_ii and start_iii). Open interest and a 60 second rule were tried for it and are not in the code. The strategy with the lock before runs on paper beside it in the evening check (Start_II_Old_Lock); Start_III stays on paper too. TE_CLOSE_T1_LOCK=off and a restart is the way back. See the system guide and the active plan.

## Teacher Execution | SENSEX expiry days: two rules against big losses | 30 December 2026

Branch claude/teacher-near-target, in Production since 30 December 16:38 (PR 184) on the owner's word, together with the profit steps below. On top of the profit steps below: a near call after more than three SENSEX calls that day with its first stop more than 28 points away is one lot; a near call that was 30 points down is sold when it is back at the buy price. No new setting; TE_SENSEX_STEPS=off is the way back for both. See the system guide and the active plan.

## Teacher Execution | SENSEX expiry days by profit steps | 30 December 2026

Branch claude/teacher-near-target on f354b503, Dev only. Start_I_Sensex_Expiry now trades near calls (T1 at most 20% above the price) with up to three lots, the first stop and profit steps at 25, 50 and 100 points; far calls with one lot and the second chance; no open interest exit; a loss limit of its own of Rs 3,500 a day. TE_SENSEX_STEPS=off is the way back. See the system guide and the active plan.

## Teacher Execution | The partner buys directly at the teacher's price | 30 December 2026

Branch claude/teacher-partner-direct on b6ffc735. Every NIFTY and SENSEX call is watched for the partner on its own and bought as soon as the price is in the teacher's range, whatever our own account does with it. Still not the day's first call, our deadlines, a stop order at the teacher's SL, one lot. See the system guide and the active plan.

## Teacher Execution | SENSEX real for the partner on every day | 30 December 2026

Branch claude/teacher-partner-sensex on f4c21ae7. A SENSEX call that is on paper for us (every day but its expiry) is now watched and bought for the partner alone: one lot, a stop order at the teacher's SL, their other limits as before, also not the day's first call. Our own account is unchanged. See the system guide and the active plan.

## Teacher Execution | Start_I_Sensex_NonExpiry_Both on paper | 30 December 2026

A fifth SENSEX run of the evening check, on days that are not a SENSEX expiry: the calls of Start_I_Sensex_NonExpiry_30 as there, and the ones it leaves out once they rose 15 points and came back 5. No real order. Rule, numbers and judgement: SENSEX_NON_EXPIRY.md.

## Teacher Execution | Start_I_Sensex_NonExpiry_30 on paper | 30 December 2026

A fourth SENSEX run of the evening check, on days that are not a SENSEX expiry: the calls of Start_I_Sensex_NonExpiry, held thirty minutes with a quarter of the best gain kept. No real order. Rule, numbers and judgement: SENSEX_NON_EXPIRY.md.

## Teacher Execution | SENSEX real only on its expiry day, and the same buy for the partner | 29 December 2026

Branch claude/teacher-near-target, released on the owner's word of 29 December, 22:00. The SENSEX rules are called Start_I_Sensex_Expiry. A SENSEX call gets a real order only when its option expires that day. TE_PARTNER_BUYS (on by default in real mode, trial, off) buys the teacher's calls in the partner's own account too (teacher_partner.py): one lot, a stop order at the teacher's SL, also calls our slots or money do not allow, not the day's first call, by our own deadlines. The partner sells. See the system guide for behavior and the active plan for limits and the way back.

## Teacher Execution | SENSEX with real money again | 29 December 2026

Branch claude/teacher-near-target on 1969afbd. From 30 December start_ii trades SENSEX with real money: second chance, up to three lots inside the day's limit, a later profit lock on the option's expiry day (TE_SENSEX_SECOND; back to paper with TE_SENSEX_PAPER=on). TE_NIFTY_NEAR is off by default. See the system guide for behavior and the active plan for evidence, limits and the way back.

## Teacher Execution | One lot when the first target is near | 29 December 2026

Branch claude/teacher-near-target on 86822d2c (it holds the two changes below too). Start_II buys one NIFTY lot instead of two when the first target is less than 8% above the price (TE_NIFTY_NEAR, on by default). See the system guide for behavior and the active plan for evidence, limits and the way back.

## Teacher Execution | Misspelled calls | 29 December 2026

Branch claude/teacher-deleted-exit on 2fc4c91d. "Targe" and other one-letter slips in "target" and "stop loss" are read when the post is then a full call (teacher_parser). See the system guide for behavior and the active plan for evidence and open wishes.

## Teacher Execution | Deleted call that we hold | 29 December 2026

Branch claude/teacher-deleted-exit on 0b58de17. A held call whose post the teacher deletes is sold at once unless it is in profit; then its stop goes to the buy plus costs (TE_DELETE_EXITS, on by default). See the system guide for behavior and the active plan for evidence and limits.

## Teacher Execution | Start_III on paper | 28 December 2026

Branch claude/teacher-start-iii on 6d7d98fd. The strategy start_iii is Start_II with one or three NIFTY lots. It trades on paper in the evening check, in the place of Start_I; Start_II keeps the real money. See the system guide for behavior and the active plan for the evidence, the decision and what would change it.

## Teacher Execution | SENSEX main and shadow on paper | 28 December 2026

Branch claude/teacher-sensex-stops on a1c5ed9b. The evening check trades the SENSEX calls on paper by two strategies (teacher_sensex_rules.py), main up to three lots, shadow two: main is the second chance, shadow is Start_I. The trader is unchanged. See the system guide for behavior and the active plan for evidence and limits.

## Teacher Execution | Start_II | 27 December 2026

Branch claude/teacher-start-ii on 2c89491c. The strategy start_ii trades NIFTY with two lots on every call, no open interest exit and 5 points of room to the first target; Start_I trades the same calls on paper in the evening check. SENSEX stays on paper. See the system guide for behavior and the active plan for evidence, limits and the way back.

## Teacher Execution | Holiday calendar | 25 December 2026

Branch claude/teacher-holidays on e95096ad. On NSE and BSE holidays of 2026 and 2027 the Teacher programs leave Zerodha alone (teacher_calendar.py). See the system guide for behavior and the active plan for the sources and the open point about the engine's own list.

## Teacher Execution | Extra NIFTY lot on paper | 25 December 2026

Branch claude/teacher-extra-lot-paper on 005275f8. The evening check keeps one more NIFTY lot beside its replay, on paper only, from 28 December (teacher_extra.py). The live trader is not changed. The owner calls the strategy pinnacle_g_stretch3_sensex_guardian Start_I. See the system guide for behavior and the active plan for evidence, limits and the bar for 2 January.

## Teacher Execution | Session close, free cash, lots after a loss | 24 December 2026

Branch claude/teacher-close-cash-lots on 3c02aee8. The session close no longer waits without a limit, the free cash includes the day's booked loss, and two lots are allowed right after a loss when open interest and the index favour the call (TE_LOSS_TWO). The day limit stays at 5,000 by the owner's decision. See the system guide for behavior and the active plan for evidence and limits.

## Teacher Execution | SENSEX on paper only | 24 December 2026

Branch claude/teacher-sensex-paper on 1f92776d. From 28 December SENSEX calls get no real order with the guardian strategy (TE_SENSEX_PAPER); the daily check trades them on paper in a second replay and reports the result. See the system guide for behavior and the active plan for evidence and limits.

## Teacher Execution | One-lot SENSEX, terms for 24 December | 24 December 2026

Branch claude/teacher-day-limit on 98bdafcc. SENSEX buys at most one lot with the guardian strategy (TE_SENSEX_LOTS), NIFTY up to three. For 24 December only: a 6,000 day limit that counts open trades and the owner's own trade, and NIFTY profit steps before the 80% lock. See the system guide for behavior and the active plan for evidence and limits.

## Teacher Execution | Faster reads and the daily check | 24 December 2026

Branch claude/teacher-fast-confirm on 46f9352a. Zerodha's order messages cut the waits between order reads (TE_ORDER_PUSH), the reader asks Telegram for new posts every 2 s in market hours (TE_FAST_READ), sale times are recorded, and each evening a separate read-only program replays the day and compares its prices with the real ones. No strategy change. See the system guide for behavior and the active plan for verification.

## Teacher Execution | Roomier NIFTY lock | 23 December 2026

Branch claude/teacher-deleted-waiting-call, Dev only. A roomier NIFTY profit lock trades with the guardian strategy (TE_NIFTY_ROOM, on by the owner's choice) and the earlier lock is recorded beside it. It is not proven better. See the system guide for behavior and the active plan for evidence.

## Teacher Execution | Deleted calls | 23 December 2026

Branch claude/teacher-deleted-waiting-call, on top of claude/teacher-sensex-guardian, Dev only. A call the teacher deletes before we bought it ends and frees its slot (TE_DELETE_CANCELS, default on). Bought trades carry on. See the system guide for behavior and the active plan for verification.

## Teacher Execution | SENSEX guardian | 23 December 2026

Branch claude/teacher-sensex-guardian, Dev only. New strategy pinnacle_g_stretch3_sensex_guardian: Stretch 3 plus a lock from 20 points of gain and an earlier open interest exit, SENSEX options only. Production stays on pinnacle_g_stretch3 until the owner decides. See the system guide for behavior and the active plan for verification.

## Teacher Execution | Real orders | 22 December 2026

Branch claude/teacher-real-execution, approved for release on 22 December. Orders no longer hold up the price feed, buy checks are shorter, only units offered inside the limit count, requests stay under Zerodha's limit, and a second Kite login in a day is taken over. TE_MODE is unchanged (paper) and is the owner's switch. See the system guide for behavior and the active plan for verification.

## Teacher Execution | Instruction handling | 22 December 2026

Branch claude/teacher-instructions, approved for release on 22 December. It adds the NIFTY trail (TE_T1_LOCK), merged later targets (TE_REPAIR_TARGETS), owner-confirmed option corrections (TE_CORRECTIONS), fresh calls taking an untouched watch (TE_FRESH_REPLACE), all on by default, and a daily report covering every posted call. See the system guide for behavior and the active plan for verification.

## Teacher Execution | Pinnacle-G | 20 December 2026

Pinnacle-G (`pinnacle_g`) implements the saved three improvements on top of G-safe-Smarter. Paper and real use the same entry and sizing logic before the broker. Mode remains independently selected by `TE_MODE`. No database migration. The production release target is paper.

- At the proposed purchase, compare the last completed index second to the exact second one minute earlier. For calls a rise is favorable, for puts a fall. Skip when the move is favorable and the three-minute OI signal is adverse or neutral. If either exact second is absent, this filter passes.
- Two exceptions allow a single lot subject to existing checks. One-minute OI may support entry when the three-minute history is absent. Flat three-minute OI does not count as missing. Alternatively the signed three-minute index move can still be adverse. The existing day give-back gate still requires favorable three-minute OI.
- Even with favorable OI, cap at one lot when the signed three-minute index move is nonnegative and strictly below one quarter of the total distance traveled. Use 13 samples 15 seconds apart with at most three seconds of backward fill. Missing path data or zero distance adds no cap. Intraday history starts empty after a restart.
- The adjusted teacher stop, adverse OI exit, trailing floor, expiry and close rules, slot limit, cash check and day loss lock remain unchanged. A second lot also requires sufficient depth and cash and no immediately preceding booked loss.

Run from the Production checkout after GitHub promotion. `scripts\teacher_trader_task.ps1 install -Strategy pinnacle_g` pins the scheduled child strategy independently of the local environment file. Use `scripts\teacher_trader_task.ps1 check` for matching read-only readiness and `scripts\teacher_trader_task.ps1 status` for the action and log. A standalone Python command uses its own environment. Use `scripts\teacher_trader_task.ps1 restart` after an authorized mode change to retain the pin. Removing the task discards the pin. For strategy rollback use `scripts\teacher_trader_task.ps1 install -Strategy gsafe_smarter`. Changing strategy never switches trading mode.

Dev verification at base f95ffb65 included 402 passing Teacher tests, including simulated Kite orders. The 60 archived comparisons matched every reference trade and 782 fill checks passed. The replay supplied aggregate OI and completed index prices. It cannot establish live execution or first-message accuracy. No real order was submitted during verification. After merge confirm the scheduled pin and one paper trader, then check a fresh Kite login and live feed on the first market day.

# Teacher Execution: resume here (written 18 Dec 2026, updated 19 Dec: strategy G-safe-Smarter)

[Teacher Execution research and decisions](RESEARCH.md) covers the six-day replay, experimental stops and next tests. Update it after each research round.

Read this first, then [STATUS.md](STATUS.md) for the history and [NEXT_PHASE.md](NEXT_PHASE.md) for the plan. Some of the rules in NEXT_PHASE.md are older than this note: **this note wins wherever the two differ.**

## Where things stand

**Git.** Dev branch `claude/teacher-execution-watch`. The commits are local only (the owner wants to push later):

- `2eea45af`: reader and parser
- `80afc4cc`: trade engine and always-on task
- `08727ba1`: second rule revision
- `24acb8eb`: final rule revision, this note, docs and ignore rules
- `27b2fe88`: **the trader** (paper and real), group bot, Kite access, the trader task
- `e29cbfc7`: Teacher group connected; no money means skip
- `dfc00713`: the four audit fixes (stop kept through a price gap, loss limit latched, per-question buttons, no stale prices); see STATUS "Audit fixes"
- `b54f4273`: the five second-audit fixes (unclear buys recovered, every held trade checked for a working stop order, stop before the buy message, a broken-off sell re-protects, day-loss cancels saved first); see STATUS "Second audit fixes"
- `b908b584`: the four third-audit fixes (5 s reconciliation against Zerodha's orders and position; paper trades left open booked at the close or next start); see STATUS "Third audit fixes"
- `d24ae767`: the seven fourth-audit fixes (fresh read before a new stop is placed after any cancel; an unclear buy ends the call; a buy that fills after the trade closed is reopened and sold; stop cancelled by id on a sell; position vs order list cross-check; real overnight trades booked only once Zerodha shows them gone; paper wallet derived from saved trades) and the crash-at-every-point tests; see STATUS "Fourth audit fixes"
- `dc792e66` (19 Dec): the fifth-audit fixes (a stop order with a lost reply is never doubled; sells and old-day bookings act only on consistent, complete Zerodha reads; an unclear buy reserves the option; the 15:35 report is marked done only after settling) and the random combined-fault days; see STATUS "Fifth audit fixes"
- `c68f5f67` (19 Dec): the sixth-audit fixes (orders of unknown outcome kept in SQLite `tt_pending` until seen or the owner answers, never by a timer; nothing new on that option meanwhile; refused stop moves replaced and stop trigger prices checked every 5 s; report marked sent only after Telegram confirms); see STATUS "Sixth audit fixes"
- `bb427a13` (19 Dec): the seventh-audit fixes (one rule in front of every sell order: it plus the working sell orders must fit what Zerodha holds; an order is settled only when finished or saved with its trade, in one write; an old recovery button cannot override a newer answer, and only `TEACHER_OWNER_IDS` accounts may answer "Not at Zerodha"; a stop is announced only as Zerodha confirms it; an undelivered question is asked again in 30 s; the fake Zerodha checks the rule after every operation); see STATUS "Seventh audit fixes"
- `d58c95f0` (19 Dec): the eighth-audit fixes (executions seen once kept in `tt_seen`, so a stale Zerodha answer is never acted on; stop and sell tags numbered from a saved counter and never repeated; an exit decision saved before anything else; every stop report read back from Zerodha first, `_verify_stop`; the always-on test rule now covers the random days too, which include stale answers); see STATUS "Eighth audit fixes"
- `e432bd90` (19 Dec): the ninth-audit fixes (entry needs two clean Zerodha reads showing the option free; the trader protects, sells and books only what its own orders bought; a trade never books more sold than bought; a failed trigger fix says NO stop; buy recovery copes with an outside purchase; random days include outside buys); see STATUS "Ninth audit fixes". `TEACHER_OWNER_IDS` is set by the owner (2 ids)
- `bd7b5903` (19 Dec): the tenth-audit fixes (working orders remembered in `tt_working` and read by id when a list leaves them out; sales by hand or by another system booked at their real price by walking the order list in fill order, and a trade's holding once sold outside never taken back; a holding gone with no sale to explain it stops new entries for the day; the funds read must also show the option free; stale data judged per option for exits); see STATUS "Tenth audit fixes"
- `5fcd9a2a` (19 Dec): the eleventh-audit fixes (the by-id check before a sell compares every quantity, so a sell by hand made larger blocks it; the last check before any sell order also checks the call's own holding from the same read and re-reads the list at the end; ownership and outside-sale prices worked out per execution from Zerodha's trade book, and nothing sold or bought while it is incomplete; a harder random suite with others acting between the trader's reads); see STATUS "Eleventh audit fixes"
- 19 Dec: the twelfth-audit fixes (a buy waits until the last read before it shows every other trade's finished orders booked, on every option, and the loss limit is checked again; orders and the trade book checked both ways, with an unexplained execution blocking every ownership-dependent action; brokerage once per order; random days judged by an independent model of the fake's executions, the harder ones on two options with a ₹300 limit); see STATUS "Twelfth audit fixes"

- 19 Dec: **strategy G-safe-Smarter** (`TE_STRATEGY`, default `gsafe_smarter`; `classic` rolls back). See "The strategy" below and STATUS "G-safe-Smarter"

**Tests.** 381 teacher tests pass: `winvenv\Scripts\python.exe -m pytest tests/test_teacher_trade.py tests/test_teacher_service.py tests/test_teacher_execution.py tests/test_teacher_trader.py`.

**Committing shared files.** `docs/SYSTEM_GUIDE.md`, `NEXT_AGENT_PLAN.md`, `HANDOVER_CHECKLIST.md` and `.gitignore` also hold other agents' uncommitted edits. Never `git add` them whole: stage only the Teacher parts with `git hash-object -w --stdin` + `git update-index --cacheinfo`.

**Production since 19 Dec 22:08 IST.** The Teacher stack was released to Production through GitHub (PR #151, merge `915e819a`; PR #152, `044b85f0`, keeps `*.session` and `data/teacher_*` out of engine images). Both Windows tasks now run from `C:\Users\Urveesh\Desktop\Production_Trading-sentinel\python-engine` with its own `winvenv` (Python 3.11.9, httpx 0.27.0, websockets 12.0, Telethon 1.46.0). The Teacher keys (`TEACHER_*`, `TE_MODE`, `TE_PAPER_WALLET`, `TE_STRATEGY`) were added at the owner's request to Production's `python-engine\.env` (backup `.env.bak-20261220`). The data files (session, `teacher_execution.db`, `teacher_trader.db`, logs, instrument lists) were copied there with both tasks stopped. Dev's copy of the session was moved to `C:\Users\Urveesh\sentinel-operations\backups\teacher-session-20261220\`, so a Dev reader cannot share the login. **Change Dev, release through GitHub, then pull in Production and run `scripts\teacher_trader_task.ps1 remove` + `install` from the Production folder.** Paths below that say `python-engine\...` now mean Production's.

**Live on this PC.**

- **"Teacher Reader (watch-only)"** reads 𝐙𝐞𝐫𝐨 𝐇𝐞𝐫𝐨 𝐏𝐫𝐞𝐦𝐢𝐮𝐦 (`-1002614416699`) as the partner, storing edit texts. Log: `python-engine\data\teacher_reader.log`. Its notices go to the Teacher group (restarted 19 Dec 10:13).
- **"Teacher Trader"** (since 19 Dec 09:12 IST) runs `teacher_trader.py` in **paper** mode (`TE_MODE=paper`, `TE_PAPER_WALLET=15000` in `.env`). Log: `python-engine\data\teacher_trader.log`. Check it with `scripts\teacher_trader_task.ps1 status` and `teacher_trader.py check` (read only).
- **Not yet proven live.** Mon 21 Dec is the first market day with live prices. Real mode has only been tested against a simulated Zerodha order book.

**The Telegram group (owner's request 19 Dec).** Group **TeacherExecutionGroup** (`TEACHER_CHAT_ID` in `.env`): the owner, the partner and **@TeacherExecution_bot**. The owner wants **all** Teacher communication there instead of the Sentinel chat: every buy, sell, skip and approval. Since 19 Dec 10:13 IST the trader, the reader and the supervisors post there (both tasks were restarted). The bot token was sent in chat, so the owner may revoke it in BotFather and put a new one in `.env`. Creating the group from the partner's account was declined, to protect that account.

**No money: skip.** When the free money (paper wallet, or Zerodha's free cash) cannot pay for the lot at the buy moment, the call is skipped and the group is told ("💸 Skipped …").

## The strategy (owner's decision 19 Dec): G-safe-Smarter

Chosen after research Rounds 4-6 ([RESEARCH.md](RESEARCH.md)); it replaces the band, profit lock, target lock and trail rows of the table below (`TE_STRATEGY=classic` brings them back, no code change). Everything else in the table still applies: teacher SL with the +5/+10 bump as the hard stop, max 2 open, 15:00/15:15, the 14:30 expiry-day rule, the Rs 5,000 day loss limit, teacher exits, "no money: skip".

- **Entry (CH).** Called range to +5 as before. Above it the call is no longer ignored: buy if the ask is at most halfway from the top of the range to T1 (and 2 below T1); higher, keep waiting.
- **Size.** 1 lot; 2 lots when the open interest of the 5 strikes around the called one (CE and PE) favours the call over the last 3 minutes, unless the last booked trade today lost, the 5-level depth cannot fill 2 lots within the limit, or the money does not cover 2 lots at the limit (then 1 lot).
- **Exit (C).** D = T1 - fill. From 80% of D gained (best bid), the stop trails the best bid by 10% of D, never below fill + max(2, costs per unit + tick). If the bid is a full D below the fill and the OI turns against the trade: sell (`oi_exit`). Stops never move down.
- **Give-back check.** Once the day's booked result has reached Rs 1,500 and then fallen to half of its best, each later call is bought only if OI favours it (otherwise cancelled with that reason). Latched for the day.
- **Data.** The trader watches both indices and 12 strikes either side of the money (nearest expiry) in Kite full mode from the session start, so the 3-minute OI history exists before a call; a call's 10 neighbours are added when it arrives. After a restart the OI history starts again (no OI signal for 3 minutes: 1 lot, no OI exit, and after the give-back point calls are skipped).
- **Proof.** The Dev trader itself (no research patches) replayed on the 20 recorded days gives the research result to the paisa on 59 of 60 day-timings (+19,780.40 / +16,958.33 / +13,179.53); the 60th differs because the trader falls back to 1 lot where the research harness skipped a call for money (+300). Research only, in-sample: not a promise of profit.

## Owner's trade rules, final as of 18 Dec (all in `teacher_trade.py`)

| Rule | Detail | Setting |
|---|---|---|
| Account | The owner's own Kite account, for paper and real trading | — |
| Size | 1 lot | `TE_LOTS` |
| One trade per message | One entry and one exit, never averaging or re-entering. At most 2 trades live at once. No second trade on the same option | `TE_MAX_OPEN` = 2 |
| Entry band | Called price to +5, never lower. **Price above the band: ignore the message at once.** Below it: wait for the price to rise into the band (this also covers the teacher's "wait for trigger / wait for 230" replies) | `TE_ENTRY_ABOVE` = 5 |
| Stop | Teacher SL. +5 if our buy − SL > 20, +10 if ≥ 30 | `TE_STOP_*` |
| Profit lock | At +3, the stop moves to entry + 1 | `TE_LOCK_ARM` = 3, `TE_LOCK_KEEP` = 1 |
| Targets | Each target reached moves the stop to target − 3. After the first target the stop also trails the peak by **5 points**. The stop never moves down | `TE_TARGET_LOCK`, `TE_TRAIL` |
| Day end | New buys stop at 15:00. Open trades retain their regular exits. Intraday square-off remains at 15:15 | `TE_ENTRY_CUTOFF`, `TE_SQUARE_OFF` |
| Expiry day (the option's **own expiry date**, not the weekday; follows holiday moves) | New buys stop at 14:30. Open positions retain their ordinary stops, trailing and exit rules | `TE_EARLY_STOP` = 14:30, `expiry=` per trade |
| Daily loss limit | Rs 5,000 net. When reached: no new trades, waiting entries are cancelled, open trades keep their stops | `TE_MAX_DAY_LOSS` = 5000, `TeacherBook.record_result` |
| Teacher exit or cancel | See the approval flow below. The engine hook is `TeacherTrade.teacher_exit()`: it cancels while waiting and sells while held | — |
| Near the first target (my proposal, **off by default**) | Once the price is halfway to T1, trail 3 below the peak, so a near-miss keeps most of its gain. Run it side by side on paper against the default before deciding | `TE_PRE_TRAIL_ARM` (off), `TE_PRE_TRAIL` = 3 |

## Teacher exit messages: what the data says and the agreed flow

**What 60 days of history show.**

- Only **4** exit-style posts: "Exit ce", "Exit positions", "Safe traders book your profit". **None was tagged** (a reply) to a call.
- About 12 tagged replies were entry conditions, posted seconds after the call: "Ignore", "Wait for trigger don't buy now", "Buy if cross 290 otherwise avoid", "Wait for 230". These are cancels and conditions, not exits.

**Agreed flow (built 19 Dec in `teacher_trader.py`).**

- **Tagged to a call we hold** (Telegram's reply id is exact):
  1. Ask the owner (Exit / Keep).
  2. **No answer in 30 s: exit.**
  3. If the trade is still waiting to buy, cancel it straight away. No approval is needed, because no money is in it.
- **Not tagged, or the link is unclear:** ask the owner, but **do not exit on timeout**. A wrong exit across parallel calls is the owner's main fear.
- A tagged "Ignore", "avoid" or "don't buy" on a call that is still waiting: cancel it.

**Approval bot configured.** The Teacher group uses its own bot. Two owner accounts were configured on 19 Dec. Production already polls the Sentinel bot. Keep the bot tokens and polling processes separate.

## Next steps, in order

1. ~~Commit the rules.~~ Done 19 Dec (`24acb8eb`).
2. ~~Approval bot and group.~~ Done 19 Dec: TeacherExecutionGroup is connected.
3. ~~Phase 3 paper runner and the real trader.~~ Built 19 Dec (`teacher_trader.py`, `teacher_broker.py`, `teacher_kite.py`, `teacher_bot.py`). See STATUS "The trader".
4. **Mon 21 Dec, first live day (paper):**
   - before 09:15, run `teacher_trader.py check`
   - watch `teacher_trader.log` and the group
   - compare each paper trade with the channel and the option's real prices
5. **Switching to real** is the owner's decision after reviewing the paper days: set `TE_MODE=real` in **Production's** `python-engine\.env`, then run Production's `scripts\teacher_trader_task.ps1 remove` and `install`. Before the first real day, run `check` (it must say "static-IP order route: set" and show the free cash).
6. Later:
   - Decide on the near-target trail after a paper shadow.
   - Decide whether approvals should survive restarts.
   - Check the stored edit texts to see what the teacher's edits change.

## Things to remember

- No AI on Telegram data (Telegram terms 1.5), and keep the account safe: one reader, this PC, read-only.
- Production is never edited. Push the branch only when the owner says.
- Analysis scripts and the 60-day report are in the session scratchpad (`zero_hero_60d.txt`) and may be gone. Rerun `teacher_userclient.py history --days 60 --out <outside repo>` if needed. The reader task holds the login lock, so stop it first with `teacher_reader_task.ps1 remove`, then `install` again.
