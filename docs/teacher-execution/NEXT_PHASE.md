# Teacher Execution: next phase

[Teacher Execution research and decisions](RESEARCH.md) covers the six-day replay, experimental stops and next tests. Update it after each research round.

19 December 2026 · The owner's trade rules (final revision of 18 Dec) are built and tested (`teacher_trade.py`). Since 19 Dec the paper and real trader exist too (`teacher_trader.py`, see the update below and STATUS).

The reading is proven: 60 days with 0 wrong buys ([STATUS.md](STATUS.md)). Next comes **trading the calls**, in two steps, each proven before the next:

1. **Paper trading with live prices (phase 3).** Every admitted call is checked against the real option price, "bought" and "sold" on paper by the rules, with costs, and reported daily. No money is used.
2. **Real orders with your confirmation (phase 4).** Each buy is sent to you with **Buy / Skip** buttons and placed only if you tap Buy. The stop and target orders are placed at the broker straight after the fill.

Fully automatic trading (phase 5) comes only after phase 4 has run cleanly. It needs your explicit go-ahead.

> **Update, 19 Dec 2026: the owner changed this plan.** The owner asked for a real trader and a paper trader at once, chosen by `TE_MODE`, with automatic entries (no Buy / Skip per call). Both are built in `teacher_trader.py`; see [STATUS.md](STATUS.md#the-trader-built-19-dec-2026). It runs as paper by default. Real orders need `TE_MODE=real` plus a restart. Steps 2–6 of phase 3 below are implemented as described there. The phase 4 order flow is implemented as limit buys, a Zerodha stop-loss order as the safety net, and marketable limit sells; phase 4's "Buy / Skip confirmation" is not built, by the owner's choice. What is still open: live proof (the first market day is Mon 21 Dec) and the owner's own check of the paper results before switching to real.

## Owner's trade rules (decided 18 Dec 2026) and where they live

These are built and tested in `python-engine/teacher_trade.py` (`tests/test_teacher_trade.py`). It is a pure rule engine: quotes go in, actions come out. Paper trading and real orders both drive the same object. The owner revised the rules three times on 18 Dec, and the table shows the final version.

| Rule | Setting (default) | Source |
|---|---|---|
| **Account.** The owner's own Kite account trades, and the paper trading too | — | owner |
| **Size.** Lots per call | `TE_LOTS` (1; 1–10 allowed) | owner |
| **One entry and one exit per message.** No averaging, no partial exits, no re-entry. No second trade on an option already being traded | `TeacherBook` | owner |
| **Concurrent trades.** At most 2 live (waiting or open) | `TE_MAX_OPEN` (2) | owner |
| **Entry band.** Buy only from the called price to 5 above it, never lower. **Above the band, the message is ignored at once**: it was wrong, or the move is gone. Below the band, it waits for the price to rise into it. The limit is at the top of the band | `TE_ENTRY_ABOVE` (5) | owner |
| **Room.** Never buy within 2 of the first target or the SL. For example, "FROM 12, T1 15" buys only 12–13 | `TE_MIN_ROOM` (2) | recommendation |
| **Giving up.** The entry is abandoned if the SL is hit before the buy, or after 60 minutes waiting below the band | `TE_ENTRY_WAIT_MIN` (60) | recommendation |
| **Stop.** The teacher's SL, raised by 5 when our buy price − SL is more than 20, and by 10 when it is 30 or more | `TE_STOP_GAP_*`, `TE_STOP_BUMP_*` | owner |
| **Profit lock.** Once 3 points in profit, the stop moves to entry + 1, so the trade cannot end in a loss. Costs are about 1 point a lot | `TE_LOCK_ARM` (3), `TE_LOCK_KEEP` (1); "66%" style is also allowed | owner ("2–3 points") |
| **Target ladder.** Each target reached moves the stop to that target − 3. The stop never moves down | `TE_TARGET_LOCK` (3) | owner |
| **Peak trail.** After the first target, the stop also follows the peak by 5 points, so it sells when the price peaks and falls back | `TE_TRAIL` (5 points; "10%" would mean 10% of the peak price) | owner |
| **Day end.** No new buy after 15:00. Sell anything still open at 15:15, even if it is still rising | `TE_ENTRY_CUTOFF`, `TE_SQUARE_OFF` | owner |
| **Expiry day from 14:30.** Only on the traded option's **own expiry date** (not every Tuesday or Thursday; it follows a holiday-moved expiry). No new buys. An open trade in profit or at par is sold. One in loss keeps its stop and is sold the moment it is back to par. The 15:15 square-off still applies | `TE_EARLY_STOP` (14:30); the expiry is passed per trade | owner |
| **Daily loss limit.** Rs 5,000 net for the day. Once reached: no new trades, entries still waiting are cancelled, open trades keep their stops | `TE_MAX_DAY_LOSS` (5000), `TeacherBook.record_result` | owner |
| **Teacher exit or cancel.** Handled by the approval flow below. The engine hook `TeacherTrade.teacher_exit()` cancels a waiting entry and sells a held one | — | owner |
| **Near the first target (proposal, off).** Once the price is a set share of the way to T1, trail the peak by 3, so a near-miss keeps most of its gain. Run as a paper shadow beside the default before deciding | `TE_PRE_TRAIL_ARM` (off; e.g. "50%"), `TE_PRE_TRAIL` (3) | proposal, owner to decide on paper results |

**Prices used.**

- **The ask** decides the buy.
- **The last traded price** decides targets, locks and the stop. Zerodha's stop orders also trigger on the last price.
- Prices are rounded to the 0.05 tick: stops and buy limits down, floors up.

**Teacher follow-ups and edits: the agreed approval flow (18 Dec).** In 60 days the teacher posted only 4 exit-style messages ("Exit ce", "Exit positions", "Safe traders book your profit"), and **none was tagged** to a call. About 12 tagged replies were entry conditions ("Ignore", "Wait for trigger don't buy now", "Buy if cross 290 otherwise avoid").

- **Tagged (a Telegram reply) to a call we hold.** The reply id links it exactly. Ask the owner (Exit / Keep). **No answer in 30 s: exit.**
- **Tagged to a call still waiting to buy** ("Ignore", "avoid", "don't buy", or an exit). Cancel it at once, with no approval: no money is in it.
- **Not tagged, or the link is unclear.** Ask the owner, but **never exit on timeout**. A wrong exit across parallel calls is the risk.
- **An edit after the buy.** Flagged to the owner, and our rules keep deciding.

The approval buttons need **their own Telegram bot** (`TEACHER_BOT_TOKEN` in `python-engine/.env`). Production's node-gateway already polls the Sentinel bot, and a second poller on that token would break Production's buttons.

## Phase 3: paper trading with live prices

**1. Find the exact option.** Load that day's instrument list from Kite: NIFTY on NFO, SENSEX on BFO.

- The call's expiry is the tag date, or the nearest listed expiry when there is no tag. It must exist in the list. The strike and CE/PE must exist for that expiry.
- The lot size is read from the list, never typed in.
- Anything not found is held.

**2. The live price check (the safety net).** At the moment a call arrives, fetch the option's live bid, ask and last price:

- The quote must be fresh (2 s or less) and the spread sane.
- The **ask must be inside the entry band**: the called price to +5 (`TE_ENTRY_ABOVE`). Example: called @95, buy only from 95 to 100.
- **Above the band, the message is ignored** (decided 18 Dec): a misread, a corrected repost or a stale call. This is what catches the "same price, different strike" reposts.
- **Below the band, wait** for the price to rise into it, for up to 60 minutes. Never buy lower.

**3. Paper fills.**

- **Entry.** At the ask when inside the range. Otherwise a resting limit that fills only if the price comes back.
- **Exit.** At your chosen target rule, or the stop, judged on live quotes. Each call is recorded with its entry, exit, reason, slippage, costs and net result.
- **Missed entries.** Recorded too. They are part of the real result.

**4. Positions close calls.** When a paper position exits, the call closes. A later call on the same option that day is then admitted, not held. This fixes most of the 82 holds seen in the 60-day test.

**5. Edits.** Decide from this week's stored edit texts: are the edits harmless (formatting or emoji) or do they change numbers? Until then, an edit that changes a call after entry is flagged to you.

**6. Daily report** in the Sentinel chat: calls, entries, misses, exits and P&L after costs.

**Done when:** an agreed number of market days (for example 10) with every call accounted for, no unexplained entry, and a P&L report you've checked against the channel.

## Phase 4: real orders with your confirmation

- **Account and access.**
  - Orders go to **one named Kite account**, via its own Kite Connect app, with a static IP registered for orders and a daily login.
  - Never fall back to another account's session.
- **Confirmation.**
  - A held or admitted call comes to you with **Buy / Skip** buttons, the exact option, quantity, price limit, stop and target.
  - It expires after a short time, for example 60 s.
  - Price and freshness are checked again on tap.
- **Order flow.**
  1. A **limit buy** (never a market order) at the checked price.
  2. Wait for the fill.
  3. **Immediately** place the stop at the broker for the filled quantity, then the target sell.
  4. Every order state is reconciled with the broker. Nothing is assumed from an "accepted" reply.
- **Limits.**
  - Maximum lots per call, maximum open positions and a maximum loss per day.
  - **Kill switch.** It stops new buys, but never blocks exits or stops.
- **Teacher follow-ups** ("exit", "book", "trail SL"). The approval flow above: tagged to our trade, ask and exit after 30 s with no answer; untagged, ask only.
- **Rehearse failures first** against a fake broker: rejections, lost replies, partial fills, restarts, and stop vs target races.

## What Sentinel already has (copy, don't modify)

You asked that Sentinel stay untouched. The plan is to **copy** the proven pieces into `teacher_*` modules or import them read-only, never edit Sentinel files. The trade-off: a later fix in Sentinel will not flow to the copy automatically.

| Need | Already in Sentinel | Use |
|---|---|---|
| Kite REST client: quotes, instrument dump, place, modify and cancel, order history, trades, positions, funds | `kite_client.py`: `get_quote` (1604), `get_instruments_dump` (2076), `place_order` (2298), `modify_order`, `cancel_order`, `order_history`, `order_trades`, `orders_snapshot`, `get_broker_positions`, `get_funds_margins`. It covers rate limits, the static-IP order route ([O25]), a required entry/exit `intent` (the halt never blocks exits) and `dispatch_certainty` (NOT_SENT, REJECTED, AMBIGUOUS, ACCEPTED) | Copy the order and quote logic, or import read-only |
| Contract book: expiries, strikes, lot size from the dump; NFO and BFO | `fno_instruments.py` `FnoInstruments(underlying, segment)`: `refresh`, `option(expiry, strike, type)`, `nearest_option_expiry`, `lot_size`, `is_expiry_day` | Import read-only |
| Limit entry with fill wait, verified unfilled entry, stop-limit, exit ladder, cancel-and-read | `fno_executor.py` `FnoExecutor`: `execute_entry`, `_wait_for_fill`, `_verify_unfilled_entry`, `place_stop_limit`, `execute_exit`, `follow_exit`, `exit_ladder_prices`, `cancel_and_read` | Copy, then re-point at the teacher account and ledger |
| Exit reconciliation and broker-quantity checks before selling | `fno_orchestrator.py` (exit reconciliation) and the 16 Dec "fresh broker quantity before any exit" fix | Copy the rules |
| Partner Kite account access | `PARTNER_KITE_API_KEY`, `_SECRET`, `_USER_ID`, `_BASE_URL` in `config.py`, used read-only by `partner_broker_sync.py` and `partner_watch.py` | Orders need that app's static IP and its own write path. Confirm first |
| Market calendar and expiry-day close | `market_calendar.py` (`expiring_index_close_time`) | Import read-only |
| Owner notifications | Sentinel bot (`TELEGRAM_BOT_TOKEN`) | Already used, `sendMessage` only |

Before reuse, confirm each against the current code. The line numbers above are from Dev `d73bca8b`.

## Decided

- **Account:** the owner's own.
- **Lots:** `TE_LOTS`, 1.
- **Stop:** the bump rule above.
- **"±10":** the profit lock (+3 arms it, +1 is kept), the target ladder and the peak trail.
- **Entry:** called price to +5. Above that the message is ignored, and it never buys lower.
- **One entry and one exit per message, at most 2 trades at once.**
- **Day end:** 15:00 and 15:15. The option's own expiry day winds down from 14:30, following holiday moves.
- **Peak trail:** 5 points below the peak.
- **Daily loss limit:** Rs 5,000 net.
- **Teacher follow-ups:** the approval flow above (30 s auto-exit only when tagged to our trade).
- **Paper trading:** uses the owner's Kite account.
- **Reader:** always-on. The Windows task "Teacher Reader (watch-only)" was installed 18 Dec with `scripts/teacher_reader_task.ps1`. It logs to `python-engine/data/teacher_reader.log`.
- **Push:** later, after the day's development.

## Still open

1. ~~**The Teacher group.**~~ Done 19 Dec: TeacherExecutionGroup. All Teacher messages go there, not to the Sentinel chat.
2. **Near-target trail** (`TE_PRE_TRAIL_ARM`, off). Decide after it has run as a paper shadow beside the default.
3. **Phase 3 "done" bar.** How many market days of clean paper trading before phase 4 (suggested 10).

## Live prices for the paper runner (design note, 18 Dec)

**Where the login is.** Production runs in Docker on this PC. The owner's daily Kite login lives in its volume (`/data/kite_token.json`, written by `token_lifecycle._persist_kite_token`), and nothing in Dev has it.

**Use a WebSocket, not REST.**

- Kite's REST quote limit is shared by every process using the same API key. Production already polls quotes (`KITE_QUOTE_RATE_PER_SEC` = 1), so a second poller from Dev could get **Production** rate-limited.
- The paper runner should instead open **its own Kite WebSocket** (Kite allows 3 per API key) for only the options it is trading.
- It reads the token read-only from the container each morning, and never writes to Production.

**Check first:** how many WebSocket connections Production already holds.
