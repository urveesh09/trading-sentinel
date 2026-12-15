<!-- CQ01-DEPLOY -->
## CQ01 deployed to Production (2026-12-15 21:07 IST, PR #150, 08ef0c29)

- The owner said to deploy the short check the same way as the profit lock. Release branch `codex/release-20261215-cq01` = evolve `b4fa9303` + the PX01 deploy docs and CQ01 commits. Release-tree suite: 6,649 passed, 4 skipped.
- PR #150 merged as `08ef0c29`. Production was fast-forwarded and engine, gateway and agent were rebuilt with SENTINEL_RELEASE_SHA, then recreated; nginx restarted; `verify_deployment.py` exit 0 (receipt `release-receipts/08ef0c29.json`). In the engine: `PARTNER_WATCH_CHECK_SHORT_ENABLED` True, `odds(1.0, 1.75, 60)` = (0.299, 0.569). No errors in the logs. No backup (no stored-data change).
- First live session: 2026-12-16. Judge the confidence from the evening scorecard's "Check confidence" line over 30+ checks.

<!-- CQ01 -->
## CQ01 short check (2026-12-15, Dev only; not deployed)

- [x] `partner_check_short.py` + wiring; flag `PARTNER_WATCH_CHECK_SHORT_ENABLED` (default True); "more" gives the full check.
- [x] Study and scripts: `docs/research/partner/2026-12-15-check-confidence/` (read-only Breeze history).
- [x] Tests: `tests/test_partner_check_short.py` 14 passed; check-related files 278 passed; full suite 6,666 passed, 4 skipped.
- Config/migration: one new flag; no tables (confidence kept in the CHECK message context).

<!-- PX01-DEPLOY -->
## PX01 deployed to Production (2026-12-15 19:32 IST, PR #149, b4fa9303)

- The owner said to put the simple profit lock in Production. Release branch `codex/release-20261215-px01` = evolve `bfb2ba11` + the SV01 docs, PX01 and PX02 commits. Release-tree suite: 6,635 passed, 4 skipped.
- PR #149 merged as `b4fa9303`. Production was fast-forwarded and engine, gateway and agent were rebuilt with SENTINEL_RELEASE_SHA, then recreated; nginx restarted; `verify_deployment.py` exit 0 (receipt `release-receipts/b4fa9303.json`). In the engine: `PARTNER_WATCH_PROFIT_LOCK_ENABLED` True, ARM 0.08, GIVE 0.30. No errors in the logs. No backup (no stored-data change).
- First live session: 2026-12-16. Judge it forward from the LOCK messages' context.

<!-- PX02 -->
## PX02 smarter-sell research (2026-12-15, research only; no runtime change)

- [x] Scripts and findings: `docs/research/partner/2026-12-15-profit-lock/` (README, FROZEN.md, extract/bench/model scripts). Production tick data read in place, read-only, `nice 19`.
- [x] Result: no variant beats PX01. PX01 unchanged (Dev 56d310fd, not deployed).
- Config/migration: none.

<!-- PX01 -->
## PX01 the profit lock (2026-12-15, Dev; not deployed)

- [x] Plan slice: NEXT_AGENT_PLAN "PX01". Behaviour: SYSTEM_GUIDE "PX01".
- [x] Production evidence (read-only): partner_watch_trips and plan versions for 13 recorder days; tick recorder per-second bids read in place (no export); frozen rules in scratchpad `sx/FROZEN.md` before the holdout.
- [x] Tests: `tests/test_partner_profit_lock.py` 8 passed (the shared `watch` fixture turns the lock off).
- [x] Dev full suite (python-engine): 6,652 passed, 4 skipped, 0 failed (13 min 01 s).
- [x] Atlas regenerated.
- [ ] Deployment: owner's word.
- Config/migration: `PARTNER_WATCH_PROFIT_LOCK_ENABLED` True; no migration.

<!-- SV01 -->
## SV01 the check's "Sentinel's rules" block (2026-12-14, DEPLOYED Dec 14 by PR #148, Production `bfb2ba11`)

- [x] Plan slice: NEXT_AGENT_PLAN "SV01". Behaviour: SYSTEM_GUIDE "SV01".
- [x] Production evidence (read-only): the scan's reject log (`fno_signals`) and live settings (`FNO_EXPIRY_DAY_ENTRIES` False, ADX min 30, stretch 0.5, 3 trades, 2 open); NIFTY Dec future 5-minute bars Nov 25-Dec 14: view vs engine 0 mismatches, 79 fires.
- [x] Tests: `tests/test_partner_strategy_view.py` 15 passed (the shared `watch` fixture turns the block off).
- [x] Dev full suite (python-engine): 6,644 passed, 4 skipped, 0 failed (13 min 05 s).
- [x] Atlas regenerated.
- [x] Deployment: owner's word (Dec 14). Release branch `codex/release-20261214-sv01` = evolve `1eb906ad` + cherry-picks of 1b8a76b0 and 9839f91b (clean); release-tree full suite 6,627 passed, 4 skipped, 0 failed; PR #148 merged as `bfb2ba11`; Production fast-forwarded, engine/gateway/agent rebuilt and recreated, nginx restarted, `verify_deployment.py` exit 0 (21:01 IST); in-engine: setting True, module loads, no errors. No backup (code only).
- Config/migration: `PARTNER_WATCH_STRATEGY_VIEW_ENABLED` True; no migration.

<!-- EQ02 -->
## EQ02 the check's moment lines and a looser bare check (2026-12-14, DEPLOYED Dec 14 by PR #147, Production `1eb906ad`)

- [x] Plan slice: NEXT_AGENT_PLAN "EQ02". Behaviour: SYSTEM_GUIDE "EQ02".
- [x] Production evidence (read-only): bare checks already answered (Dec 11 ×7, Dec 14 ×2).
- [x] Study (read-only Production futures minute bars with volume; scratchpad `eq02_moment.py`): VWAP / falling-run / morning / expiry splits mostly overlap the EQ01 signs; facts only on the new lines.
- [x] Tests: `tests/test_partner_entry_signs.py` 41 passed; partner suites 869 passed (the shared `watch` fixture turns the moment lines off).
- [x] Dev full suite (python-engine): 6,629 passed, 4 skipped, 0 failed, `pytest_exit=0` (12 min).
- [x] Atlas regenerated.
- [x] Deployment (owner: "you can deploy it in production"): release branch `codex/release-20261214-hl01-eq` = evolve `fb29d7af` + cherry-picks of HL01, EQ01, EQ02 only (Dev's research and EN651 left out); release-tree full suite 6,612 passed, 0 failed; PR #147 merged `1eb906ad`; built engine, gateway, agent one at a time, recreated, nginx restarted, `verify_deployment.py` exit 0 (17:51 IST); in-engine: the four settings True, bare check parses. No backup (code only, no migration).
- Config/migration: `PARTNER_WATCH_CHECK_MOMENT_ENABLED` True; no migration.

<!-- EQ01 -->
## EQ01 entry signs, pause after a loss, limit hint (2026-12-14, DEPLOYED Dec 14 by PR #147, Production `1eb906ad`)

- [x] Plan slice: NEXT_AGENT_PLAN "EQ01". Behaviour: SYSTEM_GUIDE "EQ01".
- [x] Study (read-only Production export and Breeze history; scripts in the session scratchpad `pfactors.py`, `entry_research.py`, `entry_analyse.py`): partner's 782 scored trades split by the four signs, held in both halves; 7-year NIFTY factors <= 1-2 points.
- [x] Tests: new `tests/test_partner_entry_signs.py` 25 passed; partner suites 853 passed (the shared `watch` fixture turns EQ01 off, as PL01; two exact `inputs` comparisons narrowed to the keys they test).
- [x] Dev full suite (python-engine): 6,613 passed, 4 skipped, 0 failed, `pytest_exit=0` (12 min 34 s).
- [x] Atlas regenerated.
- [x] Deployment: with EQ02, PR #147, Production `1eb906ad`.
- [ ] Next: the evening split forward for weeks before judging the signs; check whether pauses precede fewer quick re-buys.
- Config/migration: three settings (`PARTNER_WATCH_ENTRY_SIGNS_ENABLED`, `PARTNER_WATCH_PAUSE_AFTER_LOSS_ENABLED`, `PARTNER_WATCH_LIMIT_HINT_ENABLED`, all True); no migration (`partner_watch_state` rows `entrysigns:<day>:<position_key>`).

<!-- HL01 -->
## HL01 market lines in the check and sell warnings (2026-12-11, DEPLOYED Dec 14 by PR #147, Production `1eb906ad`)

- [x] Plan slice: NEXT_AGENT_PLAN "HL01". Behaviour: SYSTEM_GUIDE "HL01".
- [x] Study (read-only Breeze history, scripts in the session scratchpad `calib_runtime.py`, `calib2.py`): NIFTY bands ±1.36/±2.49 ATR fitted 2019-22, held out 2023-26 68.3-72.0% / 90.4-92.1%; SENSEX fails (52-61%), so NIFTY only.
- [x] Tests: new `tests/test_partner_market_lines.py` 31 passed (incl. an end-to-end crossing told once and a warning carrying the line); partner watch, levels, score and stream suites 176 passed unchanged.
- [x] Dev full suite (python-engine): 6,588 passed, 4 skipped, 0 failed, `pytest_exit=0` (12 min 25 s).
- [x] Dec 11 replay on Production's records (read-only, piped into the container): lines, warnings and the scorecard run on real plans and trips.
- [x] Atlas regenerated.
- [x] Deployment: with EQ01 and EQ02, PR #147, Production `1eb906ad`.
- [ ] Next: weeks of the evening scorecard before judging the exit line; SENSEX calibration with more data.
- Config/migration: three settings (`PARTNER_WATCH_MARKET_LINES_ENABLED`, `PARTNER_WATCH_EXIT_LINE_ALERT_ENABLED`, `PARTNER_WATCH_MARKET_LINES_SCORECARD_ENABLED`, all True); no migration (`partner_watch_state` rows `futbars:<day>:<index>`).

<!-- ON-DATA ON-LIMIT ON-AUCTION ON-MO -->
## ON 1-4 overnight EDGE fixes and shadows (2026-12-08, commit `6aaee358`, DEPLOYED Dec 8 by PR #145, Production `cbe1fea8`)

- [x] Plan slice: NEXT_AGENT_PLAN "ON 1-4" and `docs/2026-12-08-overnight-improvements-1-4-plan.md`. Behaviour: SYSTEM_GUIDE "Overnight EDGE book".
- [x] Tests: new `tests/test_overnight_limit.py` (8), `tests/test_overnight_auction.py` (6), `tests/test_overnight_mo_only.py` (2); updated universe/overnight tests; job goldens regenerated for the one new job (`edge_overnight_auction_evidence`). Dev full suite 6,555 passed, 4 skipped before the tester fixes; overnight/scheduler/golden subset 878 passed after them.
- [x] Lab: four Sonnet testers, `test/runs/sugg-01..04/RESULT.md` (git-ignored), all PASS WITH NOTES; their defects fixed (auction match window, limit fill rules, late resume, notice counts, holiday-proof proxy check).
- [x] Deployed (owner's order, Dec 8 evening): release branch `codex/release-20261208-overnight-on14` = Prod `1211caa2` + cherry-pick of `6aaee358` only (Dev's EN651 and other work NOT included); PR #145 merged as `cbe1fea8`. Release-tree suite 6,827 passed, 4 skipped, 0 failed (python-engine 6,540 + scripts/tests 287). Before deploy: a dry run of the 09:13 auction check and 09:17 exit with the release code on a copy of Production's overnight store (migration clean, all 12 held positions sold, earlier P&L unchanged). Built engine/gateway/agent, autoheal stopped, recreated, nginx restarted, autoheal started; `verify_deployment.py` exit 0 (20:50 IST), receipt `sentinel-operations\release-receipts\cbe1fea8….json`. After: no engine error logged, the `_run_edge_overnight_auction_safe` job registered, open rows unchanged (3 paper, 9 shadow, 1 EDGE_PAPER position). No backup (additive tables/columns only). The deploy was delayed ~3 h: an `fwd2.py collect` research process (SN301) had committed 40 GB and starved Docker (health timed out); it was gone by 20:30 IST (not stopped by the agent, whose stop was refused).
- Config/migration: no settings; new store tables and nullable columns created on first use; new 09:13/09:14 job; the 15:20 job runs until ~15:29:30.

<!-- PS01 -->
## PS01 /ps partner status (2026-12-08, commit `bb262c94`, deployed Dec 8 by PR #144 with PL02)

- [x] Plan slice: NEXT_AGENT_PLAN "PS01". Behaviour: SYSTEM_GUIDE "PS01".
- [x] Tests: `tests/test_partner_status.py` 13 passed; gateway `tests/unit/telegram-ps-command.test.js` 10 passed.
- [x] Gateway suite (Node 24): 18 tests in `db.test.js` and `backlog-reconciliation.test.js` fail identically without this change; all others pass.
- [x] Against Production's records (read-only): Dec 3 figures equal the skill script's (80 closed, 30/50, -20,190, reconciled). Dec 7 exposed a bug (a no-login day read as "no closed trades"), fixed and tested.
- [x] Atlas regenerated.
- [x] Dev full suite 6,823 passed, 4 skipped, 1 failed: a new test of mine that depended on test order; fixed, and the three partner files then passed in that order (175). Deployment: see PL02 below.
- [ ] Next: the owner's first /ps in Telegram.
- Config/migration: none.

<!-- PL02 -->
## PL02 partner/owner level messages (2026-12-08, Dev; commit `8272228a`, deployed Dec 8 by PR #144)

- [x] Problem, files, checks, rollout and rollback: NEXT_AGENT_PLAN "Plan slice PL02". Behaviour: SYSTEM_GUIDE "PL02".
- [x] Tests: `winvenv/Scripts/python -m pytest tests/test_partner_pnl_levels.py -q` 31 passed. With the PL01 rule file put back, 11 of them fail.
- [x] Full suite (`winvenv/Scripts/python -m pytest tests ../scripts -q`): 6,811 passed, 4 skipped, exit 0 (13 min 27 s).
- [x] Stickers: the script's five older files came out byte-identical; `partner-sigh.webp` (512 x 512 RGBA) added and looked at.
- [x] Atlas regenerated (line numbers only).
- [x] Deployed (owner's order, Dec 8): release branch `codex/release-20261208-pl02-ps01` = Prod `1e29d928` + cherry-picks of `8272228a` and `bb262c94` (not Dev's EN651); PR #144 merged as `1211caa2`. Release-tree suite 6,806 passed, 4 skipped, 1 failed (a Kite rate-limiter timing test on untouched code; its file passed 5 of 5 reruns). Built engine/gateway/agent, recreated, nginx restarted, `verify_deployment.py` exit 0 (08:01 IST, before the open). In Production: `/command/ps` 403 without the secret and 200 with it from the gateway; all 8 levels in both chats; sigh sticker present; no engine error logged. No full data backup was taken (no schema or setting change; none for the Nov 17 or Dec 2 releases either). No Telegram message was sent as a test.
- [ ] Not observed live: Telegram rendering of the sigh sticker. No broker or Telegram call was made (tests use mock transports). No sample messages were sent.
- Config/migration: none.

<!-- PL01 -->
## PL01 partner P&L levels (2026-12-02, Dev only; commit `eccb5ea1` after merge `4762c5e4`, not pushed, not deployed)

- [x] Problem, files, checks, rollout and rollback: NEXT_AGENT_PLAN "Plan slice PL01". Behaviour: SYSTEM_GUIDE "PL01".
- [x] Sync first: merged `origin/evolve/smart-strategies` (Prod `55b5e942`) into Dev as `4762c5e4`. This brought PR #141's give-back sticker code (`ac3a27ff`), which Dev lacked. Older uncommitted doc edits in this working copy were set aside and restored unchanged (the NEXT_AGENT_PLAN line-ending conflict was resolved by hand: backup bytes plus PR #141's 8 lines).
- [x] Tests: `tests/test_partner_pnl_levels.py` 22 passed. Partner suites (`tests/test_partner*.py` plus the nov03/nov06/oct13/oct15 audit files) 827 passed. Full suite: 6,802 passed, 4 skipped, exit 0 (13 min 17 s, `winvenv/Scripts/python -m pytest tests ../scripts -q`).
- [x] Mutation check: with the saved state not reloaded, the restart test fails (so it is not vacuous).
- [x] Replay (booked trades only, Production's `partner_watch_trips` read-only, 18 days Oct 27 - Dec 2): each day's events match the rule. Examples: Dec 2 = 10% warning 09:35, +25% congratulation 10:52, back to 25% at 11:03, +25% again 12:10, 10% at 12:39, owner START 12:46, -25% at 15:07. Dec 1 = -25% 09:50, -50% 12:08 and 12:30. Live values include open trades, so live days can send more.
- [x] Deployed (owner's order, Dec 2 night): release branch `codex/release-20261202-pl01` = Prod `55b5e942` + cherry-pick `7728979f` (PL01 only; Dev's EN651 NOT included). Release-tree full suite 6,785 passed, 4 skipped, exit 0. PR #143 merged as `1e29d928`; built engine/gateway/agent, recreated, nginx restarted, `verify_deployment.py` exit 0 (23:04 IST). In-engine: both flags True, all stickers present. No backup (no schema change).
- [x] Samples (owner's order): 9 partner messages (7 levels, each marked SAMPLE, with stickers) and 15 owner messages (6 owner levels + 7 partner copies), all acknowledged by Telegram; no sticker failure logged. Rendering to be confirmed by the owner's eye.
- [ ] Next: first live session (Dec 3), check `partner_watch_levels` / `partner_watch_owner_level` log lines; the valuation blind spot (Zerodha-only holdings, no price for 60 s) is deferred by the owner.
- Config: two new flags, both default True. No migration.
- Environment: Windows Dev, `winvenv` Python. No live broker or Telegram call was made.

<!-- EN650-CHECKPOINT -->
## EN650-EN651 run 2 checkpoint (2026-11-30/12-01, Dev only, local commits; validation pending)

Plan `docs/research/simulation/2026-11-30-expiry-en650-plan/`, checkpoint `CHECKPOINT.md`. EN648 amendment 2 (`66f93d14`: book age at T, description only), EN650 NO_ASK_DIP (`1814fde7` freeze before any quote record,
`7af03b16` result: 32 measured bursts on 9 days, E -Rs 4.83 a lot, p .535; the ask follows the index's next minute; EN649 does not open), EN651 (`47be0bef`: E03.2 buys NIFTY only by default, setting
`EXPIRY_E032_SENSEX_ENABLED`, open SENSEX legs still exit; not pushed, not deployed; the owner promotes it). The family-validator was stopped before returning a verdict: nothing here is called validated.
Owner: promote EN651 through GitHub when wanted; TR01 exports for EN648 are now optional. No profit is promised.

<!-- EN651 -->
## EN651: E03.2 buys NIFTY only by default (2026-11-30, Dev commit only: not pushed, not deployed; validator pending)

Owner-agreed after EN647. `python-engine/config.py` adds `EXPIRY_E032_SENSEX_ENABLED` (default False); `python-engine/expiry_e02.py` adds `entry_underlyings` (E03.2 may open new tickets on NIFTY only unless the setting is on) and
`held_underlying`, and `run_tick` reads an open ticket from its own index, returns `NOT_BUYING_SENSEX` (a choice, nothing written) on a SENSEX day with nothing open, and opens no new ticket on an index that is not allowed;
`summary_lines` says plainly that E03.2 is not buying SENSEX. `E032.underlyings` stays `('NIFTY','SENSEX')` (what it can manage): narrowing it alone would strand an open SENSEX leg (shown by a test). An open SENSEX leg still
exits, is told and settles (flat sale, latched stop, next NIFTY tick, hourly reconcile). E02, E03, E03.1, the A/B/C book and NIFTY are unchanged (NIFTY byte-identical with the setting off and on). 17 new tests in
`python-engine/tests/test_expiry_e032_nifty_only.py`; two existing tests that assumed default SENSEX buys were changed (`test_expiry_main_e032.py`); each safeguard was removed once and a test failed. Replay anatomy: it removes
15 at-once SENSEX trades on 12 used days, -Rs 2,956.94 (4 winning days +3,394.94, 8 losing days -6,351.88; 2025 +414, 2026 -3,371); NIFTY (33 trades, -Rs 1,910.53) is unchanged. Rollback: set the setting to true or revert.
The owner promotes it through GitHub. `docs/SYSTEM_CODE_ATLAS.md` regenerated. Details: `docs/research/simulation/2026-11-30-expiry-en650/EN651.md`. No profit is promised.

<!-- EN650-RESULT -->
## EN650 result: NO_ASK_DIP, real asks do not fall after an E03.2-style move (2026-11-30, Dev only, local commit; validator pending)

Study folder `docs/research/simulation/2026-11-30-expiry-en650/` (`EN650.md`, `results650.json`, `anatomy650.json`). On the ten S650 afternoons (export 20261130T103004Z, day-file hashes equal) 61 bursts: 32 picked by E03.2's
own `plan()` and measured on 9 days, 29 with no contract it accepts. E (mean ask fall minus the same day's same side's random-minute fall) = **-Rs 4.83 a lot**, standard error 32.3, p .535 -> **NO_ASK_DIP**; EN649 does not open.
The ask follows the index's next minute: it fell a mean Rs 100 a lot when the index gave back (17 bursts) and rose Rs 144 when it kept going (15), so the one-minute wait is a bet on the index. The spread at the pick is
1 tick (the engine charges one each way), and the real ask 27 s after T was below the replay's lane A buy price: the replay's entry cost is not understated. The 90% interval (-57 to +50) cannot exclude a dip up to about
Rs 50; 2025 has no asks. Separate rebuild 3,897 comparisons, 0 mismatches (checker widened by `freeze650-amend1.json` after the score; first pass kept). 52 tests. Not validated, not a deployment, no profit promised.

<!-- EN650-FREEZE -->
## EN650 frozen: do real asks fall a minute after an E03.2-style move? (2026-11-30, Dev only, local commit, before any quote record was read)

Plan `docs/research/simulation/2026-11-30-expiry-en650-plan/` (PROPOSAL SHA-256 `55feec59...d51fa5`, not independently reviewed; tester `AMENDMENT.md` A1-A8), study folder
`docs/research/simulation/2026-11-30-expiry-en650/` (`EN650.md`, `freeze650.json`). Owner sentence S650 only; no ticket limit; one lot; buying only. Before the freeze: the 61 bursts recounted from index and
future bars (34 put, 27 call, equal to the plan day by day), E03.2's own `signal()` rebuilt on the same bars equal to EN584's clocks on its 7 days (4 cues), the gate on synthetic cases, a separate
rebuild (`check650.py`) tested on an invented day. No quote record, ask or option price had been read. Tests: 52 in the folder. Nothing is validated, pushed or deployed; no profit is promised.

<!-- EN648-AMEND2 -->
## EN648 amendment 2: age of the picked book (2026-11-30, Dev only, local commit, before any forward day)

From section 6 of the EN650 plan (`docs/research/simulation/2026-11-30-expiry-en650-plan/PROPOSAL.md`). Every measured EN648 cue and baseline draw now records `book_age_s` (T minus the receive time of the picked
contract's last packet), and `judge` adds `amendment2_book_age`: the ages, and the judgement's figures for all books next to the same figures without books older than 20 s. It is description only; no rule, constant,
measure or verdict changed (7 new tests, 65 in `docs/research/simulation/2026-11-30-expiry-en643/`; the old output is identical apart from the new fields). `freeze648-amend2.json`. Tested on an invented day only; not
re-validated yet. EN648 still needs the owner's TR01 exports from 2026-12-08. Nothing here is a profit claim, a deployment or a Production change.

<!-- EN648-AMEND1 -->
## EN643-EN648 validator verdict FIXED and EN648 amendment 1 (2026-11-30, Dev only, local commits)

The family-validator re-ran every command (7 outputs byte-identical), recomputed the EN643 money from raw orders, rebuilt lanes A/B1/B2 on three dates from raw
minute data, recounted EN647 and checked EN648 imports E03.2's own `signal()` and `plan()`: one prose defect (B1's 2026 is -1,782 at Rs 20 and -1,263 free), fixed in
`54de278f` and `88edad85`; no result changed. EN648 amendment 1 (`freeze648-amend1.json`): a day folder must be named `YYYY-MM-DD` and be on or after 2026-12-08,
checked by `day` and `judge` (3 tests, 58 in the folder); no rule changed; tested, not re-validated. Details in `CHECKPOINT.md`.

<!-- EN643-CHECKPOINT -->
## EN643-EN649 run 1 checkpoint (2026-11-30, Dev only, local commits, validator pending)

Plan `docs/research/simulation/2026-11-30-expiry-en643-plan/`, checkpoint `CHECKPOINT.md`. EN643 priced (lane B1 +Rs 3,750, A -1,911 at Rs 20; STT 0.15% present, no
fix), EN644 OPTION_ONLY (index gave back on only 51.4% of cues), so EN645 (L1) and EN646 (C1X) are not run, EN647 NIFTY only, EN648 registered before 2026-12-08 (forward
from 2026-12-08, needs the owner's exports). Commits `1ece164b`, `13b3edd5`, `253cda84`, `fbe08aae`, `cbcc4b08`. Next: validator, then the owner's decisions listed in the checkpoint.

<!-- EN648-REGISTRATION -->
## EN648 registered (2026-11-30, Dev only, local commit, before the 2026-12-08 deadline, not validated)

Forward record from 2026-12-08 on the owner's sentence R2: for each NIFTY expiry the owner exports the TR01 day folder within
35 days; `en648.py day <folder> out.json` rebuilds E03.2's cue with its own `signal()` on recorder minute bars (8-minute cadence,
recorder gaps dropped), picks the contract with E03.2's own `plan()` on the recorder's depth, and measures the best ask at the cue,
+60 s and +120 s, the 5/10/20-tick touches and the index after it, against 5 seeded random minutes per expiry (seed 648); judged
once at 20 measured cues (FORWARD_DIP: cue ask drop beats the random-minute drop by at least Rs 23.60 a lot, one-sided bootstrap
p under .05, seed 6481). Tested on an invented recorder day only (23 tests: reader against TR01's `read_chunk`, bars, cadence,
picker rules, gap, seeded baseline, the judgement able to pass and fail); no real forward date, no Nov 16-17 export, no provider.
Files in `docs/research/simulation/2026-11-30-expiry-en643/`: `EN648.md`, `en648.py`, `synth648.py`, `test_en648.py`,
`make_freeze648.py`, `freeze648.json`. Configuration or migration impact: none; Production untouched; nothing pushed or deployed.

<!-- EN647-RESULT -->
## EN647 result: E03.2 on SENSEX, NIFTY only, but stale futures are not why (2026-11-30, Dev only, local commit, not validated)

Of 20 SENSEX E03.2 cues (13 used dates) 3 (15%) compared a front-future bar that had no trade (under the one-in-five line; 19% of
afternoon minutes on those dates have none). The SENSEX prompt-lane book is -Rs 2,957 on 15 trades, so the rule's second condition
holds and the recommendation is NIFTY only (a Dev configuration change for the owner to agree; Production untouched). No price scored.
Separate rebuild 0 mismatches; 5 tests. Details `docs/research/simulation/2026-11-30-expiry-en643/EN643.md`.

<!-- EN644-RESULT -->
## EN644 result: OPTION_ONLY, E03.2's one-minute dip is in the option prints, not in the index (2026-11-30, Dev only, local commit, not validated)

On the 37 NIFTY E03.2 cues (23 used dates) only 19 (51.4%, under the 55% line) saw the index give back anything in the next minute,
median -0.14 bp; so EN645 (2019-22 index test, sentence L1) is skipped by the rule, C1X is not reached and EN646 does not open;
EN648 (recorder asks from 2026-12-08) is the remaining test. The option dip itself is real in the saved prints: buying a minute
later was cheaper on 23 of 25 matched cues, median 18 ticks (Rs 67.50 a lot), against a random-minute decay baseline of 8 ticks
(Rs 23.75), so DECAY_ONLY is false. Money (description): lane A -Rs 2,912 vs B1 +3,750 on the 25 matched cues; B1 drops 8 cues
that earned +1,002 in lane A; three dates carry 55% of the gain; B2 (two minutes later) is worse than B1. Lane B2 as the plan wrote
it cannot run (AMENDMENT A1); built as the same contract re-issued at T+60. Separate rebuild 1,779 comparisons, 0 mismatches. Details
`docs/research/simulation/2026-11-30-expiry-en643/EN643.md`.

<!-- EN643-RESULT -->
## EN643 result: what E03.2 pays (2026-11-30, Dev only, local commit, not validated)

Accounting on the saved NIFTY books, no verdict. Lane B1 (buy a minute late, 25 trades) +Rs 3,750 at Rs 20 brokerage, +4,045 at
Rs 15, +4,340 at Rs 10, +4,930 at Rs 0; lane A (buy at once, 33 trades) -Rs 1,911 at Rs 20 and still -353 at Rs 0, so no fee
change rescues it. 2025 earns all of B1 (+5,621); 2026 loses -1,782 at Rs 20 and -1,263 free; without its two best dates B1 is -749. Lots per
order only multiply (3 lots B1 +13,610 on paper, same fill price assumed). All 30 sessions from 2026-04-01 carry the 0.15% sale
STT: no fix needed. Separate rebuild 260 comparisons, 0 mismatches; 9 tests. Details `docs/research/simulation/2026-11-30-expiry-en643/EN643.md`.

<!-- EN643-FREEZE -->
## EN643-EN647 run 1 rules and code frozen (2026-11-30, Dev only, local commit, not validated)

Tester run 1 of the plan `docs/research/simulation/2026-11-30-expiry-en643-plan/` (goal: make the deployed ticket E03.2
better, even a little). Frozen before any figure: EN643 (what E03.2 pays: re-price the saved NIFTY books at brokerage
Rs 0/10/15/20 and 1-3 lots per order, check the 0.15% sale STT from 2026-04-01), EN644 (where the one-minute post-cue dip
comes from: index, future, option and a random-minute decay baseline, on the 76 used NIFTY dates; routing rule and EN645's
useful size frozen in `freeze644.json`), EN647 (stale futures at SENSEX E03.2 cues; keep or drop SENSEX). Plan fix before
any score: lane B2 as written (delay 60.25 s) cannot run (the engine needs 120.25 s of sale headroom, only 120 s exist)
and would delay every sale too, so B2 is the same contract re-issued at T+60 with a fresh quote (`AMENDMENT.md` A1-A6).
Files in `docs/research/simulation/2026-11-30-expiry-en643/`: `EN643.md` (rules), `en643.py`, `en644.py`, `en647.py`,
32 synthetic tests, `check643.py`, `check644.py`, `check647.py` (separate rebuilds from raw rows), `freeze643.json`,
`freeze644.json`. Owner sentences: L1 and R2 authorised; C1X only after EN645 finds a lead. Configuration or migration
impact: none. Nothing pushed, deployed, downloaded or run live; C1 and 2023 stay closed.

<!-- EN642-RESULT -->
## EN642 result: CLOSE, the option market guesses the official closing value better than we do (2026-11-30, Dev only, local commit, not validated)

Description only, NIFTY 2025-26, 56 dates, rule frozen in `5f40f890` before any figure. Typical miss (rms, index points) of the
official closing value at 15:15 / 15:20 / 15:25 / 15:28: option market (K + C - P at the nearest strike) 7.68 / 4.66 / 2.10 / 0.72;
frozen EN637 mean 8.27 / 5.02 / 3.79 / 3.71; no-fit blend 8.16 / 4.82 / 3.27 / 3.15. Under the fixed rule the verdict is CLOSE:
the market is at or below both of ours at 15:20 (a tie, bootstrap range crosses zero) and 15:25 (clear). The settlement idea is
closed for NIFTY, EN638-EN640 stay NOT_OPENED, and the rule recommends not opening SENSEX (D1/O1 not needed). The 56 dates now
count as seen for EN638. Separate rebuild from raw rows: 224 rows, 0 mismatches; study tests 35 OK. No trading rule, no money
figure, no download, no engine run, nothing pushed or deployed; the validator was not run (owner's instruction).
Details: `docs/research/simulation/2026-11-30-expiry-en636/EN642.md`, plan-folder `CHECKPOINT.md`.

<!-- EN642-FREEZE -->
## EN642 rule and code frozen (2026-11-30, Dev only, local commit, not validated)

Extra run on the owner's instruction, description only: at 15:15, 15:20, 15:25 and 15:28 on the 56 NIFTY 2025-26
evaluation dates, who misses the official closing value by less, the option market (K + C - P at the strike nearest the
index, from each leg's last trade in the last two minutes) or our frozen EN637 model / the no-fit blend `w A + (1 - w) I`?
Decision fixed before any figure: close the settlement idea for NIFTY (and recommend not opening SENSEX) if the market's
rms miss is at or below both of ours at 15:20 and 15:25; a lead only if one of ours beats it by at least 1 point at both;
otherwise unclear. No trading rule, no money figure, no download, no engine run; the 56 dates then count as seen for EN638.
Files in `docs/research/simulation/2026-11-30-expiry-en636/`: `EN642.md` (rule and exact definitions), `en642.py`,
`test_en642.py` (17 synthetic tests; study folder 35 OK), `check642.py` (separate rebuild from raw rows),
`freeze642.json` (hashes). Configuration or migration impact: none. Nothing pushed, deployed or run live.

<!-- EN636-CHECKPOINT -->
## EN636-EN641 run 1 (NIFTY) checkpoint (2026-11-30, Dev only, not validated)

[Checkpoint](research/simulation/2026-11-30-expiry-en636-plan/CHECKPOINT.md): engine extension (`422f400f`), plan and data checks (`e07619ad`), joint freeze (`7582a7c8`), EN637 gate failed on NIFTY so EN638/EN639/EN640 not opened (`6612ba28`), EN636 random batting loses (`515cfee8`). Not validated (owner declined the validator for this run); nothing live, pushed or deployed. Open: the EN641 registration commit is due before 2026-12-08 and needs the owner's sentence R1; SENSEX needs D1 (and optionally O1). The 11 early-2024 NIFTY daily closes were last ticks, not official closes.

<!-- EN636-RESULT -->
## EN636 random batting: NIFTY result, the lottery loses (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en636/EN636.md): 144,000 seeded random last-half-hour tickets per style on 72 NIFTY expiries, one lot, real fees and a one-minute fill delay. Cheap far-out tickets average -Rs 95 on a Rs 155 stake (86% expire worthless, 2.8% pay 2x, 0.6% pay 10x), nearest-strike tickets -Rs 78 on Rs 577; the date-level bootstrap confirms a loss for both (p 0.0000) and no cheap run ended ahead (7% of nearest runs did). Of 1,000,000 players a month with 4 tickets, about 9.5% (cheap) and 24% (nearest) end ahead, 2.5% and 1.6% double their stake, 59% and 6% lose everything: a losing game still makes winners. Fixed brokerage is 15% of a cheap ticket. [Separate rebuild](research/simulation/2026-11-30-expiry-en636/check_tickets636.json) of all 31,950 engine books from raw rows: 0 mismatches. The first scoring run ignored the "must be fillable" rule (0.05% of draws); the fix and the rejected output are recorded ([amendment](research/simulation/2026-11-30-expiry-en636/freeze636-amend1.json)). A control, no profit claim. Local commit only; no validator (owner's instruction).

<!-- EN637-RESULT -->
## EN637 gate FAILED on NIFTY; EN638, EN639, EN640 NOT_OPENED (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en636/EN637.md): the frozen settlement-value model (fitted on 16 kept 2024 dates) is biased low and too narrow on the 56 evaluation dates: mean z 0.25-0.78 across 15:15-15:28 (limit 0.25), sd 1.34 at 15:15 (limit 1.33), 90% coverage 78.6% at 15:28 (floor 82%). The offset between the official value and the half-hour average moved from -2.46 points (2024) to -0.47 (2025) and -0.08 (2026); the typical miss at 15:28 is 3.7 points, about Rs 130 for one lot, the size of the Rs 150 edge EN638 needed. By the frozen rule [EN638 and EN639](research/simulation/2026-11-30-expiry-en636/EN638.md) were not scored and EN640 stays closed for NIFTY; no refit. Settlement differs from the last live bar by a median of 18.5 points, so the gap exists but this model cannot forecast it well enough. [Separate rebuild](research/simulation/2026-11-30-expiry-en636/check_gate637.json): agrees to 2e-16. No profit claim. Local commit only; no validator (owner's instruction).

<!-- EN636-FREEZE -->
## EN636-EN639 joint freeze, NIFTY run 1 (2026-11-30, Dev only, not validated, nothing scored)

[Freeze record](research/simulation/2026-11-30-expiry-en636/freeze636.json) and the engine's [binding freeze](research/simulation/2026-11-30-expiry-en636/freeze638.json), committed before any evaluation-date figure. EN637 fitted on the 16 kept 2024 dates only: beta -2.46, b 3.80 points, k 0.705. Rules, thresholds (Rs 150, with Rs 75 and Rs 300), seeds, the 72-date roster (fit 16, evaluation 56 of 2025-26) and every input and script hash are fixed; the only evaluation-date reading so far is [cue counts](research/simulation/2026-11-30-expiry-en636/counts638.json) (main arm cues on 42 of 56 evaluation dates; none on the 16 fit dates, because the 2024 lot is 25 against 75 and 65 and the threshold is in rupees a lot). A separate rebuild from raw rows (`check636.py`) agrees with the engine on 159 scratch tickets and 954 runs. Next: EN637 gate, then EN638 only if it passes, then EN636. No validator (owner's instruction). Commit local only; not pushed or deployed.

<!-- EN636-DATA -->
## EN636-EN641 run 1: data checks and amendment before any fit (2026-11-30, Dev only, not validated)

Tester plan slice [PLAN.md](research/simulation/2026-11-30-expiry-en636/PLAN.md) and [AMENDMENT.md](research/simulation/2026-11-30-expiry-en636-plan/AMENDMENT.md) for the last-half-hour plan ([PROPOSAL.md](research/simulation/2026-11-30-expiry-en636-plan/PROPOSAL.md), SHA256 checked). Run 1 is NIFTY only (no D1/O1/R1 sentence given). The plan's own settlement check found that on 11 of the 83 NIFTY dates (2024-01-04 to 2024-05-16) the stored daily close is the 15:29 last tick, not the official close; they are dropped (72 dates kept: 2024: 16, 2025: 26, 2026: 30). The check was also loosened to a majority rule so two 2026 dates with one or two stale deep-option prints are kept, rather than dropped for the very quantity EN638 tests. Index minute bars are start-stamped (375 per date). [Evidence](research/simulation/2026-11-30-expiry-en636/verify636.json). No fit, no score, no download; local commit only.

<!-- EN636-ENGINE -->
## engine: late calendar and cash settlement, for EN636-EN641 (2026-11-30, Dev only, not validated)

Opt-in extension of the shared [expiry replay](research/simulation/expiry_replay/README.md): an expiring option held past 15:29 can now settle in cash at the official index value (intrinsic value, dated exercise STT, exercise brokerage), with `Calendar.late_expiry()`, `BarSession.settlement`, `BarRules(cash_settle, one_position)` and an independent audit of the settlement order. Defaults unchanged: 76 engine tests (58 before, 18 new), archive parity (24 books, 256 orders) and raw parity (401 chunks, 158,831 packets) pass, and 48 real archived books are byte-identical between the old and new engine. Plan: [EN636-EN641](research/simulation/2026-11-30-expiry-en636-plan/PROPOSAL.md) (not independently reviewed). No family scored; the validator was not run (owner's instruction). Commit local only: not pushed, not deployed, no runtime, setting or migration change.

<!-- EN626-PILOT-NOTE -->
## EN626 pilot note: break-even comparison corrected (2026-11-30, Dev only)

[Pilot](research/simulation/2026-11-30-expiry-en630/EN626P.md): the 35-38 tick break-even is charged on both sides, the measured delay on the buy only; the note no longer sets them side by side. No figure changed.

<!-- EN626-PILOT-RESULT -->
## EN626/EN631/EN632 pilot result on the 11 stored signals (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en630/EN626P.md): 3-second delay cost averaged 41 ticks (middle value 5); second-by-second exits beat minute exits by Rs 156 a signal; quick exits worse; the waiting order missed two winners. 11 of 121 signals, unusually profitable ones: no verdict. [Separate rebuild](research/simulation/2026-11-30-expiry-en630/check626-receipt.json): 0 mismatches. Report and checkpoint updated. Nothing live.

<!-- EN626-PILOT-FROZEN -->
## EN626/EN631/EN632 pilot on stored one-second rows, frozen (2026-11-30, Dev only)

Owner asked to use the one-second data already stored. [Method](research/simulation/2026-11-30-expiry-en630/METHOD626P.md): only 11 of 121 SENSEX CROSS signals have rows for the signal's contract (from a download of each day's 09:15 strike); a pilot with no verdict, screen or forward arm. The minute exit rule repeats all 121 EN615 sales before any one-second outcome; [freeze](research/simulation/2026-11-30-expiry-en630/freeze626p.json). No download.

<!-- EN635-CLOSE -->
## EN622-EN635 final report and checkpoint (2026-11-30, Dev only, not validated)

[Report](research/simulation/2026-11-30-expiry-en630/REPORT.md) and [checkpoint](research/simulation/2026-11-30-expiry-en630/CHECKPOINT.md). No entry is confirmed; EN625's one opening was SUPPORT_BLOCKED and the 42 older SENSEX dates are now used. Next: forward recording only (EN628, recording tool not built). Nothing live, pushed or deployed.

<!-- EN625-RESULT -->
## EN625 opened once: SUPPORT_BLOCKED, 21 signals on 42 older SENSEX dates (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en630/EN625.md): 17 pairs on 12 dates against the 30 on 15 needed, so no verdict. Mostly the older SENSEX futures were too thinly traded for CROSS's futures measure. What there is points the wrong way (chosen -Rs 9,103 at 20 ticks, edge -Rs 205, index -39 points). Test (i) also SUPPORT_BLOCKED; [EN634](research/simulation/2026-11-30-expiry-en630/EN634.md): the 3-minute-exit finding did not repeat; [EN633](research/simulation/2026-11-30-expiry-en630/EN633.md) not opened. All forward arms CONTROL_ONLY. [Separate rebuild](research/simulation/2026-11-30-expiry-en630/check625-receipt.json): 0 mismatches. Nothing live.

<!-- EN625-FROZEN -->
## EN625 frozen before the one opening (2026-11-30, Dev only)

[Method](research/simulation/2026-11-30-expiry-en630/METHOD625.md) and [freeze](research/simulation/2026-11-30-expiry-en630/freeze625.json): the 42 older SENSEX expiries, primary at .05 (mark 20, UNMEASURED_DELAY, 40 beside), test (i) at .025, (g)/(h)/(j)/EN633 not opened, EN634 as description. The new loader reproduces EN615's signals and every priced figure on all 63 exposed dates, EN630's buys and 12,600 EN623 straddle returns; the separate rebuild of a full dry-run result has 0 mismatches. No older row has been read.

<!-- EN622-632-NOTES -->
## EN622 not opened; EN626 DATA_BLOCKED; EN631 and EN632 not opened (2026-11-30, Dev only)

[EN622](research/simulation/2026-11-30-expiry-en630/EN622.md), [EN626](research/simulation/2026-11-30-expiry-en630/EN626.md), [EN631](research/simulation/2026-11-30-expiry-en630/EN631.md), [EN632](research/simulation/2026-11-30-expiry-en630/EN632.md): no download (owner: use existing data), the download skill has no one-second path, and the saved Breeze login dates from 2026-11-25. CROSS's order-delay cost stays unmeasured, so EN625 uses mark 20, reports 40 and carries UNMEASURED_DELAY. Nothing was changed in the skill.

<!-- EN630-STAGE1 -->
## EN630 stage 1 (exposed, report only): in the money slightly better, weak (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en630/EN630.md): on 118 paired SENSEX CROSS signals the one-strike in-the-money option earned Rs 7,457 more (Rs 63 a signal; t 1.80, bootstrap p .025, +0.98 points per premium). Power of the t condition at half that difference on 38 new dates is about 11% at .025, far below the plan's guess. It cannot pass; EN625 test (i) decides. [Separate rebuild](research/simulation/2026-11-30-expiry-en630/check630-receipt.json): 0 mismatches. Nothing live.

<!-- EN630-FROZEN -->
## EN630 stage 1 frozen before any in-the-money result (2026-11-30, Dev only)

[Method](research/simulation/2026-11-30-expiry-en630/METHOD630.md): CROSS one strike in the money, paired with the signal's own contract, mirrored opposite. The extra spread allowance D = 3 ticks comes from quotes only (10 SENSEX days, 2,101 samples, rebuilt separately); every exposed signal sends exactly the intended contract. [Freeze](research/simulation/2026-11-30-expiry-en630/freeze630.json).

<!-- EN627-RESULT -->
## EN627 SENSEX option-implied lead: FAIL (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en630/EN627.md): 192 cues on 61 dates; at 20 ticks chosen net -Rs 32,263, direction edge -Rs 60 a cue (t -1.17) against a Rs 113 cost; added-only edge -Rs 192 (t -2.90). Five of six gate conditions fail, so EN625 test (h) is not opened. [Separate rebuild](research/simulation/2026-11-30-expiry-en630/check627-receipt.json): 0 mismatches. Nothing live.

<!-- EN627-FROZEN -->
## EN627 U-lead frozen before its score (2026-11-30, Dev only)

[Method](research/simulation/2026-11-30-expiry-en630/METHOD627.md): SENSEX option-implied price crossing a strike before the index, 63 exposed dates: 192 cues on 61 dates (126 with no CROSS13 match). Second implementation 0 mismatches; cut and corrupted rows change nothing at 192 cue seconds; a planted next-bar look-ahead is caught; [freeze](research/simulation/2026-11-30-expiry-en630/freeze627.json). No money read.

<!-- EN623-RESULT -->
## EN623 cheap-minute map: FAIL (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en630/EN623.md): in 2026 cheap minutes were no better than other minutes (NIFTY -1.4% on 24 dates, p .90; SENSEX +2.6% on 28 dates, p .30) and buying them lost 6.0% and 1.9% after costs in 8 minutes. EN633 and test (j) do not open; forward arms S-F and N-F are closed; the cheap-option premise is closed for expiry afternoons. [Separate rebuild](research/simulation/2026-11-30-expiry-en630/check623-receipt.json): 27,800 returns, 0 mismatches. Nothing live.

<!-- EN623-FROZEN -->
## EN623 frozen before any return; S-F and N-F forward rules added (2026-11-30, Dev only)

[Method](research/simulation/2026-11-30-expiry-en630/METHOD623.md): cheapness cuts fitted from price ratios only on 33 NIFTY (2024-25) and 22 SENSEX (2025) dates, causal check passed, 5,500 ratios rebuilt separately with 0 mismatches. The ratio is straddle / (index sigma in points x sqrt(minutes left)); [the freeze](research/simulation/2026-11-30-expiry-en630/freeze623.json) binds it. [Addendum](research/simulation/2026-11-30-expiry-en630/REGISTRATION628-ADDENDUM-623.md) registers the cheap-straddle forward arms. No return has been computed.

<!-- EN628-REGISTERED -->
## EN628 and EN635 forward rules registered, zero observations (2026-11-30, Dev only)

[Registration](research/simulation/2026-11-30-expiry-en630/REGISTRATION628.md) fixes six forward arms (S-A, S-B, S-C, N-A, N-B and the NIFTY CROSS control) at received quotes for expiries after this commit until 2027-04-30; the owner makes each TR01 export within 35 days. The saved E03.2 signal code rebuilds the saved clocks on all 43 exposed 2026 NIFTY dates. [Plan slice](research/simulation/2026-11-30-expiry-en630/PLAN.md) records the owner's delegation: no download (EN626 blocked, EN631/EN632 not opened), EN622 not opened. No recording tool exists yet. Nothing live, pushed or deployed.

<!-- EN618-SESSION2 -->
## EN615-EN629 session 2 done: EN618-EN621 (2026-11-30, Dev only, not validated)

[Report](research/simulation/2026-11-30-expiry-en618/REPORT.md) and [checkpoint](research/simulation/2026-11-30-expiry-en618/CHECKPOINT.md). No new entry works: EN618 NIFTY CROSS fails (closed; EN629 stays closed), EN619's added trades lose on both indices (EN625 test (g) will not open), [EN620](research/simulation/2026-11-30-expiry-en618/EN620.md) and [EN621](research/simulation/2026-11-30-expiry-en618/EN621.md) are write-ups with money not opened. None of the owner's four EN625-plan sentences was used. Next: session 3, EN626 phase A, EN627 and EN622. Nothing live, pushed or deployed.

<!-- EN619-RESULT -->
## EN619 rolling two-way lattice: not a lead on either index (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en618/EN619.md): added-only accounts NIFTY 47 trades -Rs 20,560 (6 ticks), SENSEX 91 trades -Rs 17,010 (20 ticks), negative even at 1 tick; the lattice earns less than CROSS13 on both and trades only 1 and 3 more afternoons. Added trades falsified; keep the 13:00 grid; EN625's test (g) will not open. [Separate rebuild](research/simulation/2026-11-30-expiry-en618/check619-receipt.json): 0 mismatches. Nothing live.

<!-- EN618-RESULT -->
## EN618 NIFTY CROSS with no price limit: FAIL (2026-11-30, Dev only, not validated)

[Result](research/simulation/2026-11-30-expiry-en618/EN618.md): at the 6-tick mark 122 trades, net -Rs 9,505 (2025 +6,016, 2026 -14,869); -4,972 even at 1 tick. Direction edge +Rs 18 a pair (t 0.23) against a Rs 92 cost; not above random timing. NIFTY CROSS is closed and EN629 does not open. [Separate rebuild](research/simulation/2026-11-30-expiry-en618/check618-receipt.json): 0 mismatches; one checker definition corrected in a v2 with no figure changed. Next: EN619 under its committed freeze. Nothing live.

<!-- EN618-619-FROZEN -->
## EN618 and EN619 frozen before either score (2026-11-30, Dev only)

[EN618 freeze](research/simulation/2026-11-30-expiry-en618/freeze618.json) and [EN619 freeze](research/simulation/2026-11-30-expiry-en618/freeze619.json) bind code, methods, cue lists, counts, parity, causal and rebuild checks, marks (NIFTY 6, SENSEX 20 ticks) and the engine. Next: EN618 scored once, then EN619. Nothing live.

<!-- EN618-PREPARED -->
## EN618/EN619 prepared: counts, parity, causal and rebuild checks (2026-11-30, Dev only, nothing scored)

[Plan](research/simulation/2026-11-30-expiry-en618/PLAN.md), [EN618 method](research/simulation/2026-11-30-expiry-en618/METHOD618.md), [EN619 method](research/simulation/2026-11-30-expiry-en618/METHOD619.md). Counts only: NIFTY CROSS13 133 cues/67 dates, all with a usable contract; lattice NIFTY 186/68, SENSEX 227/60; added 53 and 107, gates attainable. New money wiring reproduces all 504 saved SENSEX CROSS prompt-fill books; cut and corrupted raw rows change no cue; a second cue implementation matches 827 rows. Next: both freezes, then one score each. No engine, runtime or Production change; nothing live.

<!-- EN615_SESSION1 -->
## EN615-EN617 session 1 complete (2026-11-29, Dev only, not validated)

[Report](research/simulation/2026-11-29-expiry-en615/REPORT.md), [checkpoint](research/simulation/2026-11-29-expiry-en615/CHECKPOINT.md). Only SENSEX CROSS picks direction by more than its cost; marks are NIFTY 6 / SENSEX 20 ticks; on 2019-22 NIFTY strike crossing is not shown (index-only claim closed) and day direction at 14:30 is not shown (p 0.08, low power). EN620/EN621 money does not open. Remaining: EN618-619 (session 2), EN620-622, EN623-624. Engine tests 58, parity and raw parity pass; engine unchanged. Nothing live, pushed or deployed.

<!-- EN617_RESULTS -->
## EN617 direction lab: results (2026-11-29, Dev only)

[Report](research/simulation/2026-11-29-expiry-en615/EN617.md). B (2021-22, opened once after A choice `f6791fe9`): **L1 not shown (-0.02), so the NIFTY index-only direction claim is closed**; L5 (day direction at 14:30) +0.22, p 0.08 against 0.0167, **not shown**, with little power (date spread 1.59 vs 1 assumed). EN620 and EN621 money do not open (L5 not shown; L4 failed A). L2 A mean negative flags any EN619 NIFTY pass (C12). Exposed SENSEX is shown in index points: thin futures make the volatility scaling unusable. Independent rebuilds 0 mismatches. Not validated; nothing live.

<!-- EN617_A -->
## EN617 direction lab: A scored, choice committed before B (2026-11-29, Dev only)

[A receipt](research/simulation/2026-11-29-expiry-en615/a-results.json), 81 NIFTY dates of 2019-20: stamp-lag test passed (lag 0 0.90/0.94); date means L1 -0.04, L2 -0.12, L4 -0.11, L5 +0.06 (t 0.37, +0.03 skipped). **Goes to B: L1 and L5.** L2 and L4 A means are not positive. Independent rebuild before B: 0 mismatches; cut/corrupt checks passed. Nothing live.

<!-- EN617_FREEZE -->
## EN617 direction lab: frozen (2026-11-29, Dev only)

Owner chose the **market-hours reading** of the C3 stamp test (stamps 09:15-15:29), asked before any 2019-22 price and after the all-rows reading failed every year ([decision](research/simulation/2026-11-29-expiry-en615/stamp-decision.json), verbatim, with the C4 authorisation). [Freeze](research/simulation/2026-11-29-expiry-en615/freeze617.json) binds method, code, roster, parity and rebuild. Next: A (2019-20) scored and its choice committed, then B (2021-22) opened once. Nothing live.

<!-- EN617_CODE -->
## EN617 direction lab: code and exposed parity, not yet frozen (2026-11-29, Dev only)

[Method](research/simulation/2026-11-29-expiry-en615/METHOD617.md): L1-L5, guarded 2019-22 loader, one-time B opening, cut/corrupt causal checks and a separate rebuild. On exposed dates the lab's L1 equals `cross608.events` with the premium and option checks neutralised on 76 NIFTY and 63 SENSEX dates ([parity](research/simulation/2026-11-29-expiry-en615/parity617.json), no outcome read); L1 has 171 NIFTY cues on 72 dates. 21 synthetic tests pass. Waiting for the owner's answer on the C3 stamp reading before any 2019-22 price is read. Nothing live.

<!-- EN615_RESULTS -->
## EN615 scorecard: results (2026-11-29, Dev only)

[Report](research/simulation/2026-11-29-expiry-en615/EN615.md): SENSEX CROSS edge is +Rs 122 a pair against a Rs 40 cost at 1 tick (+124 against 76 at 20) and beats its random-time null (CROSS falsifier not triggered). NIFTY E03.2 and P21 edges (+39, +15) are below their costs (64, 53) and sit mid-null; five lists were tested and CROSS was chosen on these dates, so read one pass with care. Second implementation: 0 mismatches (its first run lacked the stated 100% horizon stop; check615_v2.py adds it). Not validated; nothing live.

<!-- EN615_FREEZE -->
## EN615 scorecard: frozen (2026-11-29, Dev only)

[Method](research/simulation/2026-11-29-expiry-en615/METHOD615.md): the plan's saved-book table must reproduce to the rupee; then each cue bought alone (chosen and opposite, prompt fill, 1/6/10/20/40 ticks), 200 seeded random-time replicates (CROSS judged at 1 tick) and a time-only horizon table. Cut and corrupted-row checks passed on all 210 in-window cues before scoring. Exposed dates; nothing live.

<!-- EN616_RESULTS -->
## EN616 spread measurement: results (2026-11-29, Dev only)

[Report](research/simulation/2026-11-29-expiry-en615/EN616.md): displayed half-spread H75 is 1.0 tick NIFTY and 3.5 ticks SENSEX, so the marks stay at the floors (**NIFTY 6, SENSEX 20**). It measures displayed quotes once a minute, not the price move before an order arrives. Second implementation: 0 mismatches. Not validated; nothing live, pushed or deployed.

<!-- EN616_FREEZE -->
## EN616 spread measurement: frozen (2026-11-29, Dev only)

[Method](research/simulation/2026-11-29-expiry-en615/METHOD616.md): displayed half-spread of the three nearest strikes, 13:00-14:59, from the 19 retained quote day files (RETAINED_DERIVED_QUOTES, no export opened). Mark = max(ceil(H75 ticks)+1, floor 20 SENSEX / 6 NIFTY); a failed gate gives the floor. No quote read yet. Nothing live.

<!-- EN615_LAB_ROSTER -->
## EN615-EN624 session 1: plan and count-only lab roster (2026-11-29, Dev only)

[Plan](research/simulation/2026-11-29-expiry-en615/PLAN.md) and [roster](research/simulation/2026-11-29-expiry-en615/lab-roster.json) for the 2019-22 NIFTY direction lab (index and futures minutes only, by exact key, no price returned). 180 of 183 expiry dates have enough minutes; 61,685 rows held by two mirrors agree. **The C3 first/last-stamp test depends on its reading:** over all stored rows every year fails (pre-open and post-close stamps exist), over the 09:15-15:29 stamps that minute tapes keep every year passes (A 81, B 99). Neither reading is chosen yet; the owner is asked before any 2019-22 price is read. Nothing scored, live, pushed or deployed.

<!-- PROMPT_FILL_VALIDATED -->
## SENSEX prompt-fill re-test: validator PASS (2026-11-29, Dev only)

family-validator (Claude Opus 5.5, session `ecf4d11f-8fb7-42d2-9767-ab7ce89751ad`) returned **PASS** for `60153dcf`, `c05026e2` and `a306b444`, so the earlier "validator pending" and "not validated" notes are closed. No arm passes the 20-tick rule; no number changed. Report wording was narrowed: the CROSS profit splits are after the fact and show no cause, and the delay did not flip the CROSS total (it did for NIFTY E03.2 and P21). Open: real prices in the seconds after a cue. Nothing live, pushed or deployed.

<!-- PROMPT_FILL_RESULTS -->
## SENSEX prompt-fill re-test: results (2026-11-29, Dev only)

[Report](research/simulation/2026-11-29-expiry-sensex-open/REPORT.md): **no arm passes** at 20 ticks. SENSEX CROSS +Rs 4,357, both years positive, -Rs 684 without its two best days. E03.2 and P21 lose, and the earlier positive NIFTY books depended on the 60 s delay. Separate rebuild: 5,456 books, 0 mismatches. Validator pending. Trade prints, exposed dates; nothing live, pushed or deployed.

<!-- PROMPT_FILL_FREEZE -->
## SENSEX prompt-fill re-test: method frozen (2026-11-29, Dev only)

[Method](research/simulation/2026-11-29-expiry-sensex-open/PLAN.md): the 121 no-limit CROSS cues plus E03.2 and P21 (both indices), bought and sold at the open of the minute starting at the decision, 1/10/20/40 ticks. Pass needs a positive total at 20 ticks, in every year, and without the best two days. Cue timing was checked from cut raw rows first; 13 NIFTY P21 cues cannot be rebuilt. No new price scored yet. Nothing live.

<!-- PROMPT_FILL_ENGINE -->
## Shared replay engine: opt-in prompt fill (2026-11-29, Dev only)

By default trade-bar orders fill at a bar starting after the decision: 60 s later on minute tapes with on-minute decisions, for buys and sales. `BarRules.fill_at_decision_open` (delay 0 only) is the opt-in alternative. Defaults are unchanged (58 engine tests, both parity gates, 6,256 saved books exact). Older freezes that hash the engine files now fail their file check by design. Not validated yet; nothing live.

<!-- EN604_614_MANIFEST -->
## EN604–614 delivery manifest hashes committed bytes

The manifest now hashes committed LF bytes so it verifies on any checkout (three older files have CRLF working copies; content is identical). No result, code or verdict changed.

<!-- EN604_614_DELIVERY -->
## EN604–614 delivered: no successor qualifies; validation pending

[Report](research/simulation/2026-11-29-expiry-en604/REPORT.md). All supported stages are developed and tested. SENSEX CROSS activity is capped by its in-source ₹1,250 limit; removing it only adds 84 trades that earn with next-open fills and lose when never buying below the signal price. NIFTY phases and the EN614 veto rejected; EN611 aliases E03; EN610 has zero observations; EN612/613 not opened. Gates: 52 engine + 13 + 5 + 11 study tests, both freezes unchanged, 4,832 books rebuilt with 0 mismatches. No external validator. Research and registry-builder changes only (new `en-overrides.json`); runtime, engine, settings and Production unchanged; Dev only, not pushed or deployed. Remaining work is the owner's: SENSEX buy-price evidence, an EN610 intake program, validation.

<!-- EN614_RESULT -->
## EN614 outcome recorded: rejected sensitivity

The opposite-premium veto (EACH) removed 7 SENSEX cues; the 6 that had traded netted +₹2,950.17 normal / +₹2,252.89 strict, so net falls to +₹6,587.75 / −₹7,194.11. The registered NET form stayed count-only. All 1,008 books rebuilt from raw rows. Fixed filter retired; no successor.

<!-- EN612_613_NOT_OPENED -->
## EN612 and EN613 recorded as not opened

No extra source passed the registered gate (EN606 fails both fills; SENSEX CROSS fails strict fills; the E03 extras fail without their two best dates), so no combined wallet (EN612) and no carried-cash path (EN613) was run. All reported totals remain separate one-day books. No collision frequency or compounding claim exists.

<!-- EN611_ALIAS -->
## EN611 recorded as an alias of normalized E03

All 25 archived P21 cues sit inside E03's 37 at the same minute and side on all 76 NIFTY dates, so "P21 else E03" is the already scored normalized E03 book. Its extra entries are tail-dependent. Native paid-add integration was not built or scored.

<!-- EN610_ACCEPT -->
## EN610 accepted as a registration with zero observations

The offline 13:00–15:00 expiry-only registration matches the frozen study contract (tested). No collector, intake program, new-date replay or live book exists; a later executable freeze and separately authorized data are required before any observation counts.

<!-- EN607_609_ATTRIBUTION -->
## EN607–609 registered analyses completed (frozen ledgers)

SENSEX CROSS: removing the ₹1,250 source limit only adds cues (old 7 cues and 5 trades unchanged). The 84 added trades net +₹7,428.38 with normal fills and −₹6,567.19 when never buying below the signal price (negative before fees). NIFTY phases: ₹1,356.88 of the ₹1,478.75 consensus shortfall comes from waiting; the within-date label shuffle shows nothing unusual. No new policy, ceiling or nominee; verdicts unchanged; exposed dates only.

<!-- EN604_605_CHECK_REPAIR -->
## EN604 isolation check repaired; EN605 checked cue by cue

Correction: EN604's ten date-order comparisons used five silent dates (all arrays zero), so they could not detect leakage. The replacement uses six signalling witnesses (30 comparisons, 28 non-zero) and plants a real signal under another date's key: the unguarded call serves it, the guarded call does not. EN605: 39/39 cues rebuild from raw-row prefixes and vanish without their newest bar. No money, runtime or setting change.

<!-- EN604_614_CHECKS -->
## EN604–614 resumed: causality, second reconstruction and open-analysis rules

Research only, Dev only; no runtime, engine, setting or Production change. New in `docs/research/simulation/2026-11-29-expiry-en604`: `check_cross.py` (CROSS rebuilt from truncated raw rows: 369 cutoffs, 0 mismatches; 121 hidden-bar controls; uncapped contracts match the original rule), `recompute604.py` (stdlib: 4,832 books / 9,920 orders / 1,296 summary fields, 0 mismatches), and `remaining604.py` with `test_remaining.py` (11 pass). The EN607/608/609/611/612 analysis rules are committed here before their outputs. Same developer session wrote the new checks; no external validator.

<!-- EN604_614_OWNER_STOP -->
## EN604–614 owner-requested checkpoint — stopped

No research job is running. Development stays local in Dev; nothing pushed
or deployed. EN614 has already scored and verified: do not rerun it.
No successor or independent validator PASS is claimed. Final documentation,
EN610–614 dispositions and any bounded review remain for explicit resume.

Tester/developer: [complete inheritance](research/simulation/2026-11-29-expiry-en604/INHERITANCE_EN604_614.md).
Planner: [lessons and next evidence](research/simulation/2026-11-29-expiry-en604/PLANNER_HANDOFF.md).
Current status: [checkpoint](research/simulation/2026-11-29-expiry-en604/CHECKPOINT.md).

<!-- EN614_FREEZE -->
## EN614 learning contrast frozen before money

[Plan](research/simulation/2026-11-29-expiry-en604/EN614-plan.md): a fixed
opposite-premium veto on expanded SENSEX CROSS. Primary NET is almost an
alias(1 changed cue/date), so no money; EACH has7 changed cues/dates.
Rules/data/counts frozen;56 unchanged date controls reused.5 tests pass.
No new614 profit, live or Production change. Afternoon-only scope preserved.

<!-- EN609_RESULT -->
## EN609 outcome recorded in Dev

[EN609](research/simulation/2026-11-29-expiry-en604/EN609.md): Paired direction control shows useful conditional side relation; full-book economics remain fragile.
3,824 modeled books/7,264 orders reconciled; verifier schema repair preserved
separately, no score changed. Same-author checks; no external validator claim.
Afternoon-only, no Production/runtime change, push or deployment.

<!-- EN608_RESULT -->
## EN608 outcome recorded in Dev

[EN608](research/simulation/2026-11-29-expiry-en604/EN608.md): Expanded SENSEX CROSS active on50 dates, positive ordinary but negative strict; unqualified.
3,824 modeled books/7,264 orders reconciled; verifier schema repair preserved
separately, no score changed. Same-author checks; no external validator claim.
Afternoon-only, no Production/runtime change, push or deployment.

<!-- EN607_RESULT -->
## EN607 outcome recorded in Dev

[EN607](research/simulation/2026-11-29-expiry-en604/EN607.md): Phase consensus and fixed delay attribution completed; no entry improvement.
3,824 modeled books/7,264 orders reconciled; verifier schema repair preserved
separately, no score changed. Same-author checks; no external validator claim.
Afternoon-only, no Production/runtime change, push or deployment.

<!-- EN606_RESULT -->
## EN606 outcome recorded in Dev

[EN606](research/simulation/2026-11-29-expiry-en604/EN606.md): NIFTY phase pilot negative under both entry-price models; not qualified.
3,824 modeled books/7,264 orders reconciled; verifier schema repair preserved
separately, no score changed. Same-author checks; no external validator claim.
Afternoon-only, no Production/runtime change, push or deployment.

<!-- EN606_609_FREEZE -->
## EN606–609 afternoon money rules frozen before scoring

[Checkpoint](research/simulation/2026-11-29-expiry-en604/CHECKPOINT.md): the
harness reproduces1,216 old books/800 orders. Source/option counts admit
NIFTY two-phase pilot and expanded SENSEX CROSS; unsupported phase arms stay
closed. Rules, inputs and16 scenarios frozen before new monetary results.
13 study/52 engine tests pass. Dev only; no live or Production change.

<!-- EN605_RESULT -->
## EN605 causal phase count accepted

[EN605](research/simulation/2026-11-29-expiry-en604/EN605.md): NIFTY has8
two-phase cues on5 exposed expiry afternoons, clearing a small pilot floor.
PHASE3/SENSEX phase money remains support-blocked.117 raw-prefix checks and
13 study fixtures pass. No monetary score, live or Production change.

<!-- EN604_ENGINE_CLOCK -->
## Research engine: external source clock, native management unchanged

The shared offline engine now optionally accepts a finer external entry
clock while retaining native option observations, later opens and management.
52 tests pass;24 archived books/256 orders and401 raw chunks/158,831 packets
reproduce. [Study plan](research/simulation/2026-11-29-expiry-en604/PLAN.md).
No price interpolation, new monetary score, runtime or Production change.

<!-- EN604_RESULT -->
## EN604 cache/reference audit completed

[EN604](research/simulation/2026-11-29-expiry-en604/EN604.md): five exposed
witness dates, ten direction-array order comparisons, deterministic cache
collision/cleanup and pre-access reserved-date refusals passed. Bounded
mechanics, not a global old-result certification; no monetary score.
Afternoon-only A1, shared₹30k/₹10k, original parents/Production preserved.

<!-- EN604_A1_EXECUTION -->
## EN604–613 execution: expiry afternoons only

Owner clarified afternoon activity across expiry days, rather than trading
all hours. [A1 and execution plan](research/simulation/2026-11-29-expiry-en604/AMENDMENT_A1.md)
retain13:00–15:00 sources and replace EN610 midday registration with afternoon
shadows. No score yet; begin bounded cache audit and causal phase counts.
₹30k/₹10k shared limit; protected dates/parents/Gold/normal F&O preserved.
Dev research only; no acquisition, live change, push or deployment.

<!-- EN604_ENTRY_PLAN -->
## 2026-11-29 EN604–EN613: test paid entry coverage after inactivity diagnosis

[Proposal](research/simulation/2026-11-29-expiry-en604-plan/PROPOSAL.md) and
[checkpoint](research/simulation/2026-11-29-expiry-en604-plan/CHECKPOINT.md).
Ten proposed, unimplemented/unscored slots: cache/reference reliability,
causal phase support and controls, SENSEX source-cap economics, locked midday
observation, E03-only complement, gated shared funding and cash continuity.
Expiry days only; separate NIFTY/SENSEX. Keep original parents, existing
forward freeze and ₹30k/₹10k shared contract unchanged. External plan
validation waived by owner; metadata/receipt review only. No new score,
acquisition/export, runtime/Production change, push or deployment.

<!-- EN594_REGISTRY -->
## Family registry rows for EN594-603

Regenerated navigation rows; the EN584 row was restored by hand because the builder took a later commit title as its result. Open the cited report before relying on a row.

<!-- EN594_603_DELIVERY -->
## EN594-603 delivered (Dev research; no validator, owner waived)

[Report](research/simulation/2026-11-29-expiry-en594/REPORT.md) and [checkpoint](research/simulation/2026-11-29-expiry-en594/CHECKPOINT.md). Silence starts in the signal rule; setups depend on minute boundaries; the morning clone is a fragile lead; staged trend memory loses; SENSEX CROSS holds a cost limit inside the signal; a fallback can displace parent buys. 14/47/8 tests pass; money rebuilt a second way with 0 mismatches. No runtime, engine or Production change; not pushed.

<!-- EN598_COVERAGE_BLOCKED -->
## EN598 2026-morning completion blocked at parity (no price)

[Coverage check](research/simulation/2026-11-29-expiry-en594/EN598.md#coverage-check): before 12:00 the older archives hold only one or two contracts a day for 42 of 43 NIFTY 2026 dates, so 0 of 43 pass the committed overlap limits. Nothing was frozen or priced; the original morning limit stands.

<!-- EN598_COVERAGE_METHOD -->
## EN598 coverage completion: method fixed before comparison

The EN598 morning run used snapshots whose 2026 option bars start at 12:00, although sealed 1 s snapshots hold those mornings. [coverage598.py](research/simulation/2026-11-29-expiry-en594/coverage598.py) fixes the overlap parity limits before any comparison; the original result stays on record.

<!-- EN603_SYNTHETIC -->
## EN603 synthetic preservation boundary

[EN603](research/simulation/2026-11-29-expiry-en594/EN603.md) (synthetic only): parent-first on ties does not preserve parent purchases; a fallback can displace them through loss allowance, the single slot, a pending or unsellable position or the six-order limit. A full parent reservation leaves a fallback nothing before the parent cutoff.

<!-- EN600_EN602 -->
## EN600-EN602 expression, paid ledger and fallback gate

[EN600](research/simulation/2026-11-29-expiry-en594/EN600.md) NOT_OPENED: no NIFTY signal with option data lacked an eligible contract. [EN601](research/simulation/2026-11-29-expiry-en594/EN601.md) lists every added signal; neither route shows it pays across years without its best days. [EN602](research/simulation/2026-11-29-expiry-en594/EN602.md) NOT_OPENED: no route passes the fallback gate.

<!-- EN599_RESULT -->
## EN599 staged trend-then-pullback entry rejected

[EN599](research/simulation/2026-11-29-expiry-en594/EN599.md): a one-minute memory adds no trade; three minutes adds 22 signals that lose in 16/16 settings (-Rs 235.04 A, -Rs 3,096.13 B). No overlap with EN306 entry intents.

<!-- EN598_RESULT -->
## EN598 morning clone priced (research only)

[EN598](research/simulation/2026-11-29-expiry-en594/EN598.md): +Rs 8,273.92 (A) and +Rs 1,994.76 (B) over 47 one-lot trades, positive in 16/16 settings, but -Rs 4,836.05 under B without its two best dates; profit is 12 trades in 2026 12:00-13:00, while 2024-25 lost. A development lead by the frozen rule, not a usable one. Second reconstruction: 0 mismatches. No runtime change.

<!-- EN598_FREEZE -->
## EN598/EN599 entry money frozen

[Freeze](research/simulation/2026-11-29-expiry-en594/entries-freeze.json): only the morning clone and the three-minute staged additions on NIFTY, EN584 expression, exits, 16 scenarios and wallet; development-lead and fallback gates fixed. Nothing priced yet.

<!-- EN598_COUNTS -->
## EN598/EN599 counts and harness parity (no new price)

[Counts](research/simulation/2026-11-29-expiry-en594/EN598-599-counts.json): NIFTY morning clone 66 eligible episodes on 39 dates and three-minute staged additions 22 on 20 dates meet the floor; the post-15:00 clone (1) and one-minute grace (0 additions) do not. The harness reproduces all 1,216 retained EN584 E03.2 books.

<!-- EN597_RESULT -->
## EN597 polling and feature clock (counts only)

[EN597](research/simulation/2026-11-29-expiry-en594/EN597.md): on 13 parity-checked dates, 1 s, 10 s and 60 s polls find identical signals. Moving the minute boundaries gives 27 episodes, 7 on the normal grid; 16 appear at only one of six offsets. No offset is selected and nothing is priced.

<!-- EN597_METHOD -->
## EN597 clock method fixed before comparison (counts only)

[clock597.py](research/simulation/2026-11-29-expiry-en594/clock597.py) sets the phase-0 parity limits against the minute tape before any phase or polling comparison is run. No result yet.

<!-- EN596_FIDELITY -->
## EN596 hidden gates and fidelity (counts only)

[EN596](research/simulation/2026-11-29-expiry-en594/EN596.md): NIFTY P21 reconstructs exactly where rebuildable. SENSEX CROSS contains a Rs 1,250 one-lot limit inside the signal: without it 57 dates would signal instead of 6; EN166 history argues against removing it. An id-keyed research cache can pass signals between dates; guarded here, older date-by-date studies unchecked.

<!-- EN595_PREDICATES -->
## EN595 simultaneous E03.2 conditions (counts only)

[EN595](research/simulation/2026-11-29-expiry-en594/EN595.md): in 13:00-15:00 efficiency fails 94% of NIFTY minutes and the pullback 63%; efficiency passes 1.7% of minutes with a pullback against 8.5% without. Removal counts are diagnoses, not trading rules.

<!-- EN594_MAP -->
## EN594 whole-expiry activity map (counts only)

[EN594](research/simulation/2026-11-29-expiry-en594/EN594.md): NIFTY E03.2 is silent in 13:00-15:00 on 53 of 76 dates because its pattern does not form there; 40 of those 53 show it at other hours (counterfactual), 13 never. Pricing snapshots hold all-day option bars only for 33 NIFTY 2024-25 dates. Tests added; no runtime change.

<!-- EN594_FOUNDATION -->
## 2026-11-29 EN594-603 foundation and checkpoint (no family result yet)

[Checkpoint](research/simulation/2026-11-29-expiry-en594/CHECKPOINT.md): one per-clock table over the 76 NIFTY and 63 SENSEX exposed dates matches the isolated Production signal at all 52,125 clocks. A research cache keyed by object address contaminated the first builder (rejected, fixed); EN585 saved early-window flags agree with the clean rebuild. No count report, price, engine, runtime or Production change.

<!-- EN594_RUN_PLAN -->
## 2026-11-29 EN594-603 implementation started (Dev research only)

[Plan slice](research/simulation/2026-11-29-expiry-en594/PLAN.md): the diagnostics EN594-597 run first; entry money for EN598-603 opens only under the rules fixed there. No runtime, engine or Production change.

<!-- EN594_INACTIVITY_PLAN -->
## 2026-11-29 EN594–EN603: investigate expiry inactivity before new entries

[Proposal](research/simulation/2026-11-29-expiry-en594-plan/PROPOSAL.md)
and [checkpoint](research/simulation/2026-11-29-expiry-en594-plan/CHECKPOINT.md).
Ten proposed, unimplemented/unscored families: full-session coverage, source
predicate conjunctions, hidden windows/reconstruction, feature clocks,
conditional explicit retiming and staged-trend entries, expression and paid
coverage, and causal parent-preservation tests. The previous funnel covered
13:00–15:00, not a whole expiry. Existing parent policies/forward freeze stay
unchanged; ₹30k wallet/₹10k shared all-in ceiling, no new ₹2,500 clamp.
Source/receipt and planning checks only; no raw-market revalidation, new
score, acquisition/export, external review, push or deployment. Dev only.

<!-- EN584_593_DELIVERY -->
## EN584–593 delivery verified in Dev

The [report](research/simulation/2026-11-29-expiry-en584/REPORT.md) and [checkpoint](research/simulation/2026-11-29-expiry-en584/CHECKPOINT.md) record every family disposition, 55 tests, reconciled orders and the empty prospective scoreboard. No implementation changes reached Production.

<!-- EN588_593_COVERAGE -->
## EN588–593 closed at their registered gates

The [coverage and integration decisions](research/simulation/2026-11-29-expiry-en584/DISPOSITIONS.md) record missing next-expiry and received information, the original earlier-window restriction and no eligible auxiliary.

<!-- EN587_WITNESS_RESULT -->
## EN587 activation gate

[EN587](research/simulation/2026-11-29-expiry-en584/EN587.md) found zero persistent exit witnesses in the two supported matched paths per lane. The premium-damage exit remains support-blocked, with no new pricing.

<!-- EN586_SLEEVE_RESULT -->
## EN586 EARLY-only result

[EN586](research/simulation/2026-11-29-expiry-en584/EN586.md) reran the supported EARLY-only contrast in the shared book and native minute dispatcher. Removing LATE improved exposed net. EARLY remained negative in 2026 and concentration checks under entry stress.

<!-- EN586_SLEEVE_FREEZE -->
## EN586 branch test freeze

The [branch support receipt](research/simulation/2026-11-29-expiry-en584/EN586-counts.json) admits EARLY only versus combined. LATE and SENSEX CROSS fall below the episode floor. The native one-lot/no-add replay is conditional on two changed dates in the standardized comparison.

<!-- EN585_FUNNEL_RESULT -->
## EN585 completed P21 funnel and loss attribution

The [EN585 receipt](research/simulation/2026-11-29-expiry-en584/EN585.md) covers 16,680 eligible clocks. Most inactivity is before original selection. Exact independent native matching supports only a few funded-loss decompositions; incomplete paths remain unknown.

<!-- EN584_MATCHED_RESULT -->
## EN584 completed source benchmark

The [EN584 results](research/simulation/2026-11-29-expiry-en584/EN584.md) compare both source feeds in the shared one-lot model on 76 NIFTY dates. Common purchases match and E03.2 has seven extra purchases. Both are negative in 2026; SENSEX normalization remains underpowered.

<!-- EN584_MATCHED_FREEZE -->
## EN584 matched benchmark freeze

The guarded minute count and shared-engine one-lot comparison are frozen in the [Dev study](research/simulation/2026-11-29-expiry-en584/PLAN.md). NIFTY meets the actionable count gate. SENSEX has seven P21 episodes. The separate forward scoreboard is registered from this commit date.

<!-- EN584_ENGINE_SEAL -->
## EN584 protected expiry evidence

The shared offline engine enforces the C1/reserved seals in tape, snapshot and freeze routes. EN584–593 execution follows the [active plan](research/simulation/2026-11-29-expiry-en584/PLAN.md). Engine checks and prior Q parity passed in Dev.

<!-- EN584_PLANNER_AFTER_S1 -->
## 2026-11-29 research plan: ten conditional slots after S1 closure

EN584–EN593 are **planned, not implemented/scored**. Read
[the proposal](research/simulation/2026-11-29-expiry-en584-plan/PROPOSAL.md)
and [checkpoint](research/simulation/2026-11-29-expiry-en584-plan/CHECKPOINT.md).
The owner's request waives external plan review. Accept EN582 SIGN_ONLY and
keep S1 pricing/C1 closed. Priority is matched E03/P21 identity and protected
loading, P21 coverage/loss attribution and branch-specific dated economics.
Conditional exit/time/expiry-expression work and genuinely different received
information require their own count/data gates. SENSEX P21's top-two-removal
lead stays separate from poor NIFTY2026 scaling. No new price/data query,
strategy score, runtime/source change, acquisition/export, push or deployment.
Production and normal F&O untouched; other agents' working edits preserved.

<!-- EN582_VALIDATED -->
## 2026-11-29 research: EN582 direction stage validated

family-validator (claude-opus-5-5, medium) returned
[PASS](research/simulation/2026-11-29-expiry-en582/VALIDATION.md) and changed no
repo file. PASS means the work matches its plan; the verdict stays SIGN_ONLY, not
SENSEX_PASS, so the S1 line is closed for this round and the sealed cohort stays
sealed. One rounding slip in the report's descriptive range is corrected; no
receipt, code, runtime or atlas change. Not pushed or deployed.

<!-- EN582_RESULT -->
## 2026-11-29 research: EN582 SENSEX direction is SIGN_ONLY; the S1 line closes for this round

On 57 SENSEX cue dates T was +0.047 (t 0.45), placebo p .361, -0.003 without the
two largest dates and T_pb +0.058; exact paise reads the same. This is not
SENSEX_PASS, so under amendment A1 EN576-EN583 are not opened, no S1 order is
priced and the sealed cohort stays sealed. It is a direction result, not a
falsification or a money result. A second calculation has no mismatch; 42
engine, 31 earlier study and 8 new tests pass. Validation pending. No engine,
runtime, setting or atlas change. Not pushed or deployed.
[Report](research/simulation/2026-11-29-expiry-en582/SENSEX.md) and
[checkpoint](research/simulation/2026-11-29-expiry-en582/CHECKPOINT.md).

<!-- EN582_GATES -->
## 2026-11-29 research: EN582 count gate and stamp test (b) pass

Under the committed freeze: 57 of 63 SENSEX dates have a counter-day cue (19 in
2025, 38 in 2026; at least 30 required). Stamp test (b) favours start stamps in
both years (2025: .632 against .167; 2026: .757 against .074). No forward move
was computed. No runtime or atlas change. Not pushed or deployed.

<!-- EN582_FREEZE -->
## 2026-11-29 research: EN582 SENSEX direction test frozen

Amendment A1 stage only: no order is priced. SENSEX stamp test (a) passed: 510
of 510 complete minutes match under start stamps, 11 under end stamps. The
frozen EN575 estimand is imported unchanged; the new code adds the pass rule
under both tie readings and the 2025/2026 split. A Day-0 dry run equals EN575's
Day-0 T and T_pb, a second calculation matches it under both readings, and 8
synthetic tests pass. At this freeze no SENSEX probe or forward move had been
computed. No engine, runtime, setting or atlas change. Not pushed or deployed.
[Plan](research/simulation/2026-11-29-expiry-en582/PLAN.md).

<!-- EN582_GATE_AMENDMENT -->
## 2026-11-29 research: a SENSEX direction test now gates all remaining S1 families

[Amendment A1](research/simulation/2026-11-29-expiry-en582-gate/README.md)
answers EN575's SIGN_ONLY. The next run is EN582's SENSEX direction stage alone.
No S1 order is priced unless it passes T > 0, placebo p <= .05, T without its two
largest dates > 0 and T_pb > 0 under both tie readings; a scored miss closes
EN576-EN583 for this round and leaves the sealed cohort unopened. Two read-only
rounds by the claude2 family-verifier: EN582 went REVISE to PROCEED_PILOT, the
other seven are PROCEED_PILOT. Read its REVIEW_RESOLUTION.md for binding
conditions B1 and B2 and the order of work. Before batch J the engine itself must
refuse sealed dates. Planning odds are modest: an effect of the 2024-25 size
passes about 31-37%, and a 2026-only Day-0-size effect about 47-66%.

Planning only: no SENSEX probe or forward move, no order, and no engine, runtime,
setting, migration or atlas change. Dev only; not pushed or deployed. Checks: both
review packets pass `check_agents.py`; 42 engine and 22 + 9 study tests pass; the
EN575 headline recomputes from its receipt.

<!-- EN575_VALIDATED -->
## 2026-11-29 research: EN574 and EN575 validated, Batch I closed

family-validator (claude-opus-5-5, medium) returned
[PASS](research/simulation/2026-11-28-expiry-en574/VALIDATION.md) for both and
changed no tracked file. PASS means the work matches its plan and reconciles;
EN575 stays SIGN_ONLY with the transfer not established. One BRIDGE.md statement
about archive access is corrected; no number, code, runtime or atlas change.
Not pushed or deployed. EN576-EN583 not started; four owner questions are open.

<!-- EN575_RESULT -->
## 2026-11-29 research: EN575 SIGN_ONLY, transfer not established

[EN575](research/simulation/2026-11-28-expiry-en574/TRANSFER.md): on 41 T1 dates
T is +0.205 (Day 0 +0.453), placebo p .177, -0.004 without the two largest dates,
T_pb +0.151. One single-cue date carries most of it. A second calculation matches
with no mismatch. Direction only: no order, money, successor, runtime or atlas
change; not pushed or deployed. EN574 and EN575 await one validator pass.
EN576-EN583 not started; C1 sealed.

<!-- EN575_GATES -->
## 2026-11-29 research: EN575 gates pass under freeze f98dbb9b

41 of 52 T1 dates have a counter-day cue (minimum 30). Condition C2 passes in
both years: start-stamp correlation 0.923 (2024) and 0.896 (2025) against -0.003
and 0.040 for end stamps. No forward move read yet. Next: the one score.

<!-- EN575_FREEZE -->
## 2026-11-29 research: EN575 direction test frozen before T1 signals

[freeze575](research/simulation/2026-11-28-expiry-en574/freeze575.json) binds
the section 4.5 estimand, gates, labels and secondaries. On Day 0 the scorer
reproduces 291 planner numbers and a second calculation matches with no
mismatch. No T1 probe, direction or forward move has been computed. Direction
only; no order, money, runtime or atlas change. Next: count gate, condition C2,
then one score.

<!-- EN574_RESULT -->
## 2026-11-29 research: EN574 parity-underlying bridge tested (validation pending)

[EN574](research/simulation/2026-11-28-expiry-en574/BRIDGE.md): every blocking
check passes (22 source/policy tests, 42/42 Day-0 witness dates, both
minute-stamp gates, census on 157 dates, 60/60 boundary numbers). The witness
needs the IEEE (K + CE) - PE double at exact ties; open for review. Research
code and docs only: no engine, runtime, setting or atlas change, no order priced,
no push or deployment. Next: EN575 freeze, then its one direction-only score.

<!-- EN574_CHECKPOINT -->
## EN574 checkpoint: stopped in progress; EN575 not started (Dev only)

[Checkpoint](research/simulation/2026-11-28-expiry-en574/CHECKPOINT.md) and [resume note](research/simulation/2026-11-28-expiry-en574/INHERITANCE.md). The shared-engine parity extension and the exact 42-date Day-0 probe witness pass; the witness needs the rounding-dependent double form at 7 exact ties. Remaining in EN574: study tests, both minute-stamp gates, census report, boundary check, probe origin and results commit. No family is complete, no 2024-25 or SENSEX probe or outcome was built, nothing was priced and no validator ran (the owner will validate later). C1 stays sealed; one copy-only repeat of C1 date 2024-01-11 without the prospective flag is disclosed there.

<!-- EN574_ENGINE_U -->
## EN574 engine fix: parity underlying uses the specified double form (Dev only)

The parity tape now emits U as the left-to-right double (K + CE) - PE, which the frozen Day-0 witness used; exact-paise U read 7 of its first returns earlier, each an exact price tie. `round(close * 100)` still gives exact paise. Tester checks: 42 engine tests, both parity gates and the unchanged 3,816-book trade-bar digest. [Engine checkpoint](research/simulation/expiry_replay/CHECKPOINT.md). No validator verdict; no runtime, setting, push or deployment change.

<!-- EN574_ENGINE -->
## EN574 engine extension: parity underlying and last-print buy stress (Dev only)

The shared expiry engine has an opt-in put-call-parity underlying (U = K + CE - PE, close-only) built from copy-only mixed snapshots, plus an opt-in no-better-than-last-print buy rule with an audited decision close. [Plan](research/simulation/2026-11-28-expiry-en574/PLAN.md), [engine checkpoint](research/simulation/expiry_replay/CHECKPOINT.md). Tester checks: 30 old and 11 new tests, quote and raw parity, and 3,816 retained EN564 trade-bar books identical before and after. No validator verdict; no runtime, setting, push or deployment change.

<!-- EN574_PLANNER -->
## Claude-reviewed next-ten expiry plan: EN574–EN583

Current plan: docs/research/simulation/2026-11-28-expiry-en574-plan/. Read
REVIEW_RESOLUTION.md (binding conditions C1–C5), then PROPOSAL-R2.md. All ten
families are PROCEED_PILOT after two read-only rounds by the persistent claude2
family-verifier; R1 had left EN583 REVISE. On EN564–573's 42 exposed NIFTY
expiries the retest direction more often reverted, mostly after failed
counter-day probes. Candidate S1 (buy the day-direction leg at that return, on a
put–call-parity underlying) is mined from those 2026 dates. 104 NIFTY 2024–25
expiries that earlier sources could not read split into 52 rule-unseen test dates
and 52 sealed confirmation dates. No new policy was priced; no successor,
runtime, setting, migration, acquisition, Production, push or deployment. Dev
only. Reproduction, boundary and handoff checks pass with fixed hashes; the 30
shared-engine tests passed. Remaining: family-tester batches I–M, I first.

<!-- EN564_FINAL_DELIVERY -->
EN564-573 delivery completed in Dev. REPORT.md and CHECKPOINT.md bind the exposed results, carried validator receipts and final verification. The scoped Terra check reconciled the eligible studies; 6,614 research books and 36,777 orders were rechecked, with no successor qualified.

<!-- EN573_RESULT -->
Morning, midday and all-day NIFTY process added trading and produced negative base net. The common six-intent cap displaced 196 matched afternoon reference buys per primary arrival.

<!-- EN572_RESULT -->
The EN572 native and minute-shadow cues rarely coincide exactly. The two supported NIFTY direction choices both lost at the ordinary and adverse base arrival settings after fees.

<!-- EN571_RESULT -->
EN571 compared 197 and 198 identical primary model buys and complete wallets. Both stall overlays worsened net under both base arrivals. The shared engine README documents its optional fill-aware callback and matched-buy helper.

<!-- EN572_H_FREEZE -->
The native-minute clock census and matched-direction gate admitted NIFTY EN572. All three additional NIFTY session-window arms passed. SENSEX common-direction support spans two dates and its afternoon reference has only nine viable actions, so the affected H comparisons remain unpriced.

<!-- EN571_MATCH_FREEZE -->
EN571 bound the prior identical buys and the shared filled-position callback. Ordinary/adverse reference purchases gave 173 stall and 102 fee-positive stall witnesses across 36 and 32 exposed NIFTY dates respectively before counterfactual exits were priced.

<!-- EN570_RESULT -->
EN570 actual menus reopened a three-date NIFTY route pilot. Both alternative routes earned less than nearest observed on the same dates. No SENSEX route price study.

<!-- EN569_RESULT -->
The paired EN569 NIFTY failure-reversal arm beat original direction at both base arrivals. Three-tick slippage at .25s makes it negative. SENSEX paired evidence remains below the gate.

<!-- EN568_RESULT -->
EN568 trend-conditioned NIFTY retests earned modest positive base totals. Both become losses without their best two dates. The complementary stream lost in all six scenarios.

<!-- EN568_G_FREEZE -->
Batch G froze the 42 NIFTY context and failed-break cases. A same-clock gate found 302 paired NIFTY actions over 31 dates and five SENSEX actions over two dates. Each of the two EN570 route contrasts qualified on three NIFTY calendar dates before any route was priced.

<!-- EN554_CARRY_VALIDATION -->
Independent validation of the carried archives is recorded in CARRY_VALIDATION.md. The EN555-C result applies to the frozen first witness-eligible interpretation. The alternate ten-cue reading remains unpriced, EN554 remains reserved at its next date, and EN563 has no integration score.

<!-- EN567_RESULT -->
EN567 acceptance before a return reduced the loss under both base arrivals. Both acceptance subgroups lost money. Unknown-gap classification and SENSEX support remain explicit.

<!-- EN566_RESULT -->
EN566 reached materially different rolling episodes. The rolling-range wallet lost across all six NIFTY execution scenarios. SENSEX changed-cue support was inadequate.

<!-- EN565_RESULT -->
EN565 scored 42 exposed NIFTY dates in the shared one-lot S lane. Plain return and all first breaks lost. The opposite arm was positive at both base delays and slipped below zero with the 3s fee stress.

<!-- EN565_F_FREEZE -->
Batch F froze six NIFTY arms, the six declared execution scenarios and the already-exposed session inputs before scoring. The SENSEX reference has only nine potentially fundable cues, so its dependent comparisons remain unpriced.

<!-- EN564_BRIDGE -->
EN564 established a causal trade-bar retest bridge and a fixed strict coverage mode on 42 NIFTY and three SENSEX sessions. Independent SQLite and prefix checks passed. See docs/research/simulation/2026-11-28-expiry-en564/BRIDGE.md. EN564 prices no new policy.

<!-- EN564_AUDIT_EN571_MATCH -->
The shared bar executor now exposes a read-only confirmed purchase to optional exit overlays and can replay an isolated identical buy. Current callers keep their callback contract. The Q audit also rejects tampered deadline-anchored cues. Thirty mechanics tests pass.

<!-- EN564_ROSTER -->
EN564 registered the intersection of the second-data presence list and
affirmatively exposed session cohorts. 211 dated sessions may be sealed.
Sixty-five unknown-exposure sessions and two reserved sessions remain closed.
Coverage and per-arm support are next. This registration has no P&L.

<!-- EN564_ENGINE_DEADLINE -->
The shared expiry replay accepts an optional per-intent buy deadline in both
lanes and a bounded as-of bar window. EN564 uses an index/option-only snapshot.
29 mechanics tests pass. No runtime, configuration or migration impact.

<!-- EN564_PLANNER51 -->
## Reviewed expiry family plan: five carries, ten new shared-engine studies

See docs/research/simulation/2026-11-28-expiry-en564-plan/README.md. EN554,555,561,
562,563 carry unchanged; existing result validation remains owed. New EN564–573
received actual Claude review: nine stage-limited pilots, EN570 money data-blocked;
no hard R2 defect, with mandatory cohort-clock/event-alias freeze conditions.
Shared engine used for broad exposed-date S timing/direction; Q execution separate.
Metadata151/127 presence is not coverage.27 shared tests,24-book executor parity
and old delivery manifest rechecked. No new market score, acquisition, export,
reserved outcomes, runtime/configuration/migration change, push or deployment.
Production and normal F&O untouched. Proposal hash and actual review receipts
are in the handoff; this is planning review, not profit or old-validator PASS.

<!-- SHARED_EXPIRY_REPLAY -->
## Shared offline expiry replay

Family studies can reuse the engine in docs/research/simulation/expiry_replay.
It reads sealed Sentinel depth or sealed Breeze trade bars, supports event and
1/10/60-second decisions, and shares a separately audited cash and risk ledger.
Keep quote and bar-proxy results separate. Start with the package README and
CHECKPOINT. Verified 27 mechanics tests, 24 archived parity books and raw
recorder parity. Dev research only. No runtime, configuration, migration,
Production change, push or deployment.

<!-- EN554_CONTROLLER50 -->
## EN554-EN563 controller checks; validation still pending (2026-11-28)
No family has a family-validator verdict: batch A's relay ended without one and
batches B-D were not started. Separate controller checks
(docs/research/simulation/2026-11-28-expiry-en554/controller_checks/) matched
3,610 modeled orders in 328 books against raw November 17 received depth with no
discrepancy and reproduced the base-fee net totals; the tester's tests and full
replay also reproduced. They do not test cue/exit rule conformance or signal
causality, fee amounts, count gates, EN554 or EN563. One exposed expiry, no
successor. Dev only, not pushed or deployed. See the study CHECKPOINT.md.

<!-- EN554_BATCHPLAN50 -->
## EN554-EN563 validation batches A-D (all families still validation pending)

Family testing now runs in batches of at most three families with one
validator per batch (25d8f608, 18f005fb). The earlier single-session run that
committed EN554-EN563 (1a3d0c76..58d17c72) was stopped and left no validator
verdict for any family. Batches: A shared foundation, parity, counts, freezes,
reference and EN555-EN557; B EN558-EN560; C EN561-EN563; D (last) EN554
registration, attribution and delivery manifest. A family stays validation
pending until its batch returns PASS or FIXED. Per-family status is in
docs/research/simulation/2026-11-28-expiry-en554/CHECKPOINT.md. This entry is
documentation only: no score, runtime, setting, migration, Production change,
push or deploy.

<!-- EN554_DELIVERY50 -->
## EN554-EN563 delivery: exposed-date diagnostics, validation pending

Study docs/research/simulation/2026-11-28-expiry-en554/. Money-tested with
their own result commits: EN555, EN556, EN557 (tight limit only), EN558,
EN559, EN560, EN561, EN562; shared reference commit. EN557 first-packet is an
alias. EN554 is registration only (money DATA_BLOCKED, batch suspended at the
reserved November 23). EN563 is a count-only ledger (integration
SUPPORT_BLOCKED). 23 new policies plus reference, 288 whole-book records,
delivery554.json binds commits, frozen inputs and audits. Findings on one
exposed expiry: reclaim entry, one-buy-per-excursion, ATM/ITM at full size,
the looser boundary and the reclaim deadline were below plain retest; the
tight limit bought no cheaper lot; range targets rest on one campaign; 10s
polling lowered the retest median. No successor or qualification. Independent
family-validator verdicts are recorded in the study checkpoint. Dev only: no
runtime, setting, migration, data acquisition, Production change, push or
deploy. Atlas unchanged (315 runtime modules).

<!-- EN562_RESULT50 -->
## EN562 result: retained-state decision cadence (one exposed expiry)

Synthetic harness 17/17, then all twelve phases. At 1s the median phase stays
near event-driven (full 0.25s median 10,369.85 against 11,023.39). At 10s
full-size medians are 9,507.11 / 4,209.23 rupees (0.25s / 3s) against
11,023.39 / 9,607.01, worst 3,105.79 / 2,235.28; one lot medians 1,906.16 /
1,370.61 against about 1,965. Misses came from both polling (price above the
original ceiling at the check) and arrival non-fills; one winner is also
displaced by account path. Exits stayed event-driven, which favors polling.
Implementation feasibility only; no live cadence change. EN562-Q.json: 1,586
audited orders, 1,920 schedule cue dispositions rebuilt.

<!-- EN561_RESULT50 -->
## EN561 result: range projection and no-target exits rest on single trades

The fixed range-projection target (EN561-B) beat C0 on identical buys and
its whole books beat the reference (one lot 2,042.55 / 2,269.75 against
1,961.45 / 1,968.08), but one campaign supplies it: without the largest
trade it trails the reference in all four base books. No target (EN561-C)
holds about 480s, helps identical buys, trails in three of four whole books
and is negative without its largest campaign. Lowest-priority diagnostic;
no runner transfer or distance search. EN561-Q.json: 576 audited orders.

<!-- EN560_RESULT50 -->
## EN560 result: unproven-thesis deadline (one exposed expiry)

Exiting at break+120s without a reclaim (EN560-B) was below plain retest in
every base book and on identical buys (one lot -976.37 / -885.54 rupees),
cutting two recoveries to save one loss. The value-damaged variant (EN560-C)
changed one purchase per book (a stopped-out put): paired +214.09 / +207.60
one lot, whole one-lot book still slightly below the reference. Report with
EN555-B: one reclaim premise, not two confirmations. EN560-Q.json: 576
audited order rows, 144 paired books.

<!-- EN559_RESULT50 -->
## EN559 result: looser adverse boundary still hurts plain retest

EN559-C (edge minus K, never tighter than the return) cost less than the
archived return-price exit B on identical buys but remained below C0: one lot
-1,067.19 / -1,125.58 rupees paired (B -1,693.24 / -1,514.83); full
-2,877.21 / -2,569.05 (B -6,717.82 / -4,774.80). Whole books also trail C0.
It saved two losses and cut two recoveries per book. No missing-quote holds.
Post-hoc single-date diagnostic; it licenses no transfer to P21 or EN524.
EN559-Q.json: 336 audited order rows, 96 paired books.

<!-- EN558_RESULT50 -->
## EN558 result: contract routes are expression, not edge (one exposed expiry)

At one lot the dated ATM route netted 2,296.20 / 2,800.28 rupees (0.25s / 3s)
against the OTM reference 1,961.45 / 1,968.08, with about 2.3 times the
premium at risk; ITM1 netted 1,842.06 / 1,777.17. Under the same shared
10,000 room at full size both routes were below the OTM reference
(ATM 7,136.43 / 6,682.77; ITM1 2,913.98 / 3,173.66; reference 11,023.39 /
9,607.01). Per 100 rupees of premium the OTM route earned most in whole books.
Spread crossing was minor. EN558-Q.json, decomposition and audit (484 order
rows on two paths, 144 route cues rebuilt).

<!-- EN557_RESULT50 -->
## EN557 result: tighter retest limit; first-packet alias (one exposed expiry)

EN557-B (min of break and return ceilings) never bought one lot cheaper: all
six admitted one-lot buys are identical to plain retest (1,961.45 /
1,968.08). In the one-lot cohort it paid the same price on every common fill
and missed one losing 3s fill. Full size 11,333.61 / 8,054.98 against
11,023.39 / 9,607.01 is a sizing and one-miss effect, not better prices.
EN557-C (first post-arrival packet only) is ALIAS_REUSE and was not scored.
EN557-Q.json: 272 audited order rows, 72 limits rebuilt on a second path.

<!-- EN556_RESULT50 -->
## EN556 result: one buy per canonical excursion (one exposed expiry)

The 26 emitted breaks form 5 excursions and the six archived plain-retest
campaigns came from 3 of them, so they are not six independent tries. One
intent per excursion was below the reference in every base book: one lot
1,093.54 / 1,242.72 against 1,961.45 / 1,968.08; full 6,444.22 / 7,381.51
against 11,023.39 / 9,607.01. It removed more winning than losing money.
This corrects activity and independence claims; it does not say dedup is
wrong in general. EN556-Q.json: 120 audited order rows, 60 excursion intents
rebuilt on a second path.

<!-- EN555_RESULT50 -->
## EN555 result: reclaim and band-touch entries (one exposed expiry)

Reclaim above K (EN555-B) was below plain retest in every base book: one lot
-16.17 / 517.72 rupees at 0.25s / 3s against 1,961.45 / 1,968.08, and it paid
more on all seven common one-lot episodes at 0.25s. Band touch (EN555-C) was
below at one lot (1,625.95 / 1,564.62) and above at full size (12,117.14 /
14,749.69); on identical episodes it was usually dearer. No arm is a
successor or a reversal of EN30's fresh null. Audit: 386 order rows on two
paths, 152 exit decisions and 144 cue rules rebuilt (EN555-Q.json).
The frozen verifier had a lookup defect for band cues without a return;
verify554.py (v2) corrects only that check. Scores unchanged.

<!-- EN554_REFERENCE50 -->
## EN554-EN563 shared plain-retest reference records

REF-Q.json: 12 records. Base and adaptive +5 reuse the archived EN527 plain
retest rows by hash; the new pure +5 (frozen intents) records keep all
intents feasible. Audit: 144 order rows on both audits, 48 exit decisions
rebuilt. One lot base net 1,961.45 / 1,968.08 rupees (0.25s / 3s); full
11,023.39 / 9,607.01. One exposed November 17 expiry; not new evidence.

<!-- EN554_FREEZES50 -->
## EN555-EN562 money freezes opened after count-only gates

family-freeze-*.json (study 2026-11-28-expiry-en554) bind the foundation,
parity, each committed count receipt and scoring code. Opened: reference plus
23 new policies (EN555-B/C, EN556 dedup, EN557-B, EN558 ATM/ITM1, EN559-C,
EN560-B/C, EN561-B/C, twelve EN562 phases): 288 planned whole-book records,
limits 24 and 300. Not opened: EN557-C (alias), EN554 (data blocked), EN563
(support blocked). Scores follow on the exposed November 17 tape only.

<!-- EN554_REGISTRATION50 -->
## EN554 registration only (money DATA_BLOCKED)

EN554-REGISTRATION.md and .json (study 2026-11-28-expiry-en554) register the
unchanged plain EN527+C0 primary against first break at one lot, the full
secondary roster including retest_opposite, adapter input requirements and the
eligibility ledger. Secondary membership follows activation or alias counts:
EN557-C is excluded as an alias. Chronological position 1 is the reserved
November 23 NIFTY expiry: RESERVED_AWAIT_OWNER, batch suspended, zero of ten
eligible dates; December 1 has not occurred. No reserved or new-date outcome
was read and no acquisition folder searched. Registration receipt only.

<!-- EN563_RECEIPT50 -->
## EN563 count-only collision ledger (integration SUPPORT_BLOCKED)

EN563-ledger.json (study 2026-11-28-expiry-en554). Verified in all four base
retest books: plain EN527 uses its sixth shared intent at 13:43:38.351.
P21's only November 17 cue, 14:00:01 NIFTY 25500 CE at 17.45, is displaced
by the shared six-intent cap alone: the book was flat, out of cooldown and
had room of 6,366-9,505 rupees for a 1,181.96-rupee one-lot claim; no claim
windows overlap. P21 standalone (archived) did fill it. Plain retest also
raised 12 cues after the sixth intent. No combined book or money; no
per-source quota. Integration waits for two new funded Q dates and a frozen
P21 adapter. Receipt only, not a tested family result.

<!-- EN554_COUNTS50 -->
## EN555-EN562 count-only freeze inputs (no money)

Committed count receipts in docs/research/simulation/2026-11-28-expiry-en554/.
Active for money: EN555-B reclaim (13 cues) and EN555-C band touch (24);
EN556 one-intent dedup (26 breaks form 5 excursions; six funded retests span
3); EN557-B tighter limit (14 of 20 limits change); EN558 ATM and ITM1
routes; EN559-C looser adverse boundary; EN560-B/C 120s deadline; EN561-B/C
range target; EN562 twelve phases (synthetic harness 17/17). EN557-C
first-packet is ALIAS_REUSE of plain retest on all 48 admitted intents and
gets no score. A second-path check rebuilt cue clocks, limits, routes, 240
exit decisions and 240 phase rows. Counts are not results; nothing is chosen
by money sign. No runtime, Production, data, push or deploy change.

<!-- EN554_PARITY50 -->
## EN554-EN563 execution: November 17 parity PASS

The new dated adapter and serialization layer rebuild the accepted EN527-Q
ledgers byte for byte: 48 rows (break, retest, retest_bid and opposites;
both arrivals, sizes and archived fee arms), identical preflight witnesses,
and the confirmed-boundary port reproduces archived EN541 decisions, paired
and whole books. Both audits agree on 460 orders; tests46 (95), test49 (6),
the 5,664-row delivery audit and 144 retest witnesses pass. Serialized episode
fields equal an independent raw-array reconstruction. This is reproduction
of accepted results, not new strategy evidence. Count-only stages open next.
No runtime, setting, Production, push or deploy change.

<!-- EN554_FOUNDATION50 -->
## EN554-EN563 execution: foundation freeze (research only)

Study docs/research/simulation/2026-11-28-expiry-en554/ implements the
reviewed PROPOSAL-R2 (SHA256 5db3913c...) in new files: a dated NIFTY
received-depth adapter, EN527 source port with serialized episode fields, a
parameterized book port with the registered variants, a second-path rule
witness, an independent audit, a synthetic cadence harness and 28 tests.
RULES.md is the executable freeze with the five R2 clarifications.
Plan slice and gates: PLAN.md there. Parity (byte-identical November 17
EN527 ledgers) must pass and be committed before any count or money stage.
No new count or score yet. No runtime code, setting, migration, data
acquisition, Production change, push or deployment. Reserved November 19
SENSEX and November 23 NIFTY stay unopened. Atlas regenerated: 315 runtime
modules, no change (research files under docs/ are not indexed).

<!-- EN554_PLANNER50 -->
## Claude-reviewed next-ten expiry proposal

The current plan is docs/research/simulation/2026-11-28-expiry-en554-plan/
PROPOSAL-R2.md, with original Claude reviews and final REVIEW_RESOLUTION.md.
Eight bounded pilots EN555–EN562 passed planning review; count-only gates
precede any score. EN554 money replication is data-blocked; EN563 integration
is support-blocked, with registration/collision-only stages allowed.
No strategy was implemented or scored. Ancestor101 mechanics checks,
5,664 financial rows and144 retest witnesses pass. Owner30,000/10,000 shared
session contract remains. No arbitrary2,500 ticket or three-lot candidate cap.
No reserved-data access, acquisition, Production change, push or deployment.

<!-- EN553_DELIVERY49 -->
## Ten-family received-depth research delivery

Completed ten separate family result commits in docs/research/simulation/2026-11-28-expiry-en553. The manifest binds
all ten, two pre-score freezes and 5,664 independently reconciled order rows.
Six new and 95 prior mechanics tests pass. Plain EN527 retest earned positive
net with one lot and full supported size at both delays on November 17, the
sole exposed receipt date. Confirmed EN541 boundary failure helped EN524
re-entry but reduced EN527 gains. Morning confirmation was inactive and
whole-position liquidation fit every observed sale. No repeatability claim.

Use the study REPORT and CHECKPOINT, raw family ledgers and delivery49.json.
The atlas was regenerated and still indexes 315 runtime modules. Dev
research only. No settings, migration, Production change, push or deploy.

<!-- EN542_RESULT49 -->
## EN542 received-depth follow-up result

Whole and sliced exits aliased on 42 matched purchases. Restart and unresolved inventory exercised in fixtures.
See docs/research/simulation/2026-11-28-expiry-en553/EN542.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN541_RESULT49 -->
## EN541 received-depth follow-up result

Confirmed structural invalidation helped EN524 re-entry. Applying the same mechanism to EN527 reduced its gains.
See docs/research/simulation/2026-11-28-expiry-en553/EN541.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN538_RESULT49 -->
## EN538 received-depth follow-up result

The friction and prior-noise allowances were order aliases and worsened the activated full-size matches.
See docs/research/simulation/2026-11-28-expiry-en553/EN538.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN536_RESULT49 -->
## EN536 received-depth follow-up result

The EN525 midpoint exit worsened the matched result. Archived native P21 and C0 had exact one-lot buy joins.
See docs/research/simulation/2026-11-28-expiry-en553/EN536.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN529_RESULT49 -->
## EN529 received-depth follow-up result

Bid and spread-aware exits aliased on the 84 matched cohort instances. Early deterioration exits cut some large gains.
See docs/research/simulation/2026-11-28-expiry-en553/EN529.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN527_RESULT49 -->
## EN527 received-depth follow-up result

Plain retest was positive at one lot and full supported size in both arrival scenarios. This is a one-date replication hypothesis.
See docs/research/simulation/2026-11-28-expiry-en553/EN527.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN525_RESULT49 -->
## EN525 received-depth follow-up result

Rejection lost under both arrivals. Option confirmation lost at the early arrival and did not fill at the later one.
See docs/research/simulation/2026-11-28-expiry-en553/EN525.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN524_RESULT49 -->
## EN524 received-depth follow-up result

All three full-size fade and rejection contrasts lost in both arrival scenarios under C0.
See docs/research/simulation/2026-11-28-expiry-en553/EN524.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN522_RESULT49 -->
## EN522 received-depth follow-up result

The opening range and first break were executable on one date. Neither accepted-crossing arm activated.
See docs/research/simulation/2026-11-28-expiry-en553/EN522.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN553_RESULT49 -->
## EN553 received-depth follow-up result

Rolling watch coverage increased, but funded campaign counts did not. Both rolling books lost at the slower arrival.
See docs/research/simulation/2026-11-28-expiry-en553/EN553.md and its audited quote ledger. Exposed November 17
NIFTY research in Dev. No runtime, configuration, migration or deployment.

<!-- EN553_EXIT_FREEZE49 -->
## Fixed-purchase exit and liquidation freeze

Frozen EN529/536/538/541 cohorts and decision activation and EN542 sized
liquidation cohorts live in the same documented Dev study. EN536 nominates
the EN525 rejection midpoint before net selection. EN538 uses the named
EN550 trail overlay with received bid marks. These are exposed cohorts and
the exit freeze introduces no Production code, settings or migration. The
five entry result ledgers already reconcile on their actual packet fills.

<!-- EN553_ENTRY_FREEZE49 -->
## Received-depth follow-up freeze for EN553 and nine resumed questions

Dev research only in docs/research/simulation/2026-11-28-expiry-en553. Prior records and reserved dates are preserved.
The November 17 opening range passes the stated coverage rule. One morning
cross activates; neither confirmation does. The fixed, rolling pair and
rotating menu yield 186, 182 and 254 count-only cues. See the plan, rules,
preflight and committed entry freeze. No strategy results, runtime setting,
migration or deployment in this freeze. Six new score-path mechanics tests
passed. The regenerated atlas still indexes 315 runtime Python modules.

<!-- EXPIRY_NEXT_TEN48_PORTABLE_IDENTITY -->
## Next-ten proposal portable identity correction

Use PROPOSAL48-v2.json in docs/research/simulation/2026-11-28-expiry-next-ten.
V1 is preserved: it hashed a CRLF Windows diagnostic JSON while Git stored LF.
Explicit LF writes and Git-blob verification now bind the portable payloads.
Ten family rules, prior results and all diagnostic counts are unchanged.
No market score, new family, runtime/config, Production, push or deployment.

<!-- EXPIRY_NEXT_TEN48_REVIEW -->
## Next ten: finish supported questions rather than repeat a generation

Reviewed accepted Dev0e3cd1fb:95 mechanics tests, financial verifier and final
delivery manifest pass again. Fourteen tested families are scoped pilots,
diagnostics and a replay, not fourteen qualified full-source searches. The
twenty-three conditional dispositions are retained. No new strategy scored.

Read docs/research/simulation/2026-11-28-expiry-next-ten/README.md, REVIEW48,
FAMILIES48 and PROTOCOL48. Seven priority and two partial questions are resumed
under their original IDs; EN553 alone adds a rolling causal watch-universe
contrast. Fixed reactive watch coverage was2 of82 recorded options. Morning
receipts exist, but full range/chooser/tail feasibility still needs checking.

Shared owner session-risk contract unchanged. Larger P21 sizing amplified
NIFTY2026 losses; no candidate2,500 cap is reintroduced. Q remains one exposed
expiry; S and reserved cohorts retain their boundaries. Independent custom
family-verifier review is pending, not implied by checks. Proposal/count-only
review in Dev; no runtime/normal-F&O/Production, export/provider, push or deploy.

## EN516–EN552 recorded research delivery (2026-11-28)

Fourteen tested families have distinct local result commits. Twenty-three
remain unopened or have only cross-family controls. Real received-depth
evidence for rapid economics is one exposed expiry. The literal first-dip
rule lost. Sustained bids also lost under both delay scenarios after requiring
a changed displayed book. Same-entry faster exits did not activate. The
amended P21 budget reaches late entries and adds, with full exposure
increasing NIFTY 2026 losses without adding ordinary funded dates.
No prospective nominee, Production source change, normal F&O change,
migration, push or deployment. See the study report, checkpoint and manifest.

## EN521 changed-book confirmation result (2026-11-28)

Requiring a distinct displayed bid/ask book changed the baseline
sustained-cue count from 204 to 186. The corrected ordinary/adverse
nets are −₹803.21 / −₹993.21 (gross −₹481.00 / −₹835.25).
The initial timestamp-only arms were +₹1,188.32 / +₹1,814.35.
The two versions share zero exact buy packets within either scenario.
The correction can move or cancel an entry and change later cooldown,
attempts, position life and selected campaigns. In this case those
dependencies remove the apparent paid improvement on the same expiry.

With ₹5 more per order and regenerated friction cues, the corrected
results are −₹1,016.11 / +₹147.64. The original timestamp-only price
and side controls remain historical sensitivity. This pilot leaves
no both-delay, corrected sustained-bid winner. Preserve the original
receipt and commit as superseded for sustained confirmation.

## EN521 repeated-display confirmation correction (2026-11-28)

The original confirmation accepted an advanced exchange stamp even when the
displayed bid and ask books were identical. That conflicts with the required
independent confirmation. Retain the original results and freeze an exact
threshold, risk and exit match requiring change in the displayed book at
confirmation. This is a correction on the same exposed date, with the
separately frozen fee stress included. Distinct snapshots are still not a
claim of exchange order IDs or actual replenishment.

## EN550 fixed-purchase trade-second stop and trail (2026-11-28)

On November 17 the archived paid 130-unit P21 buy was reused per fill arm,
with no adds in any scenario. The 8 minute and 288 second marks did not
trigger the common loss/trail overlay before its held-time exit. Minute,
one-second and confirmed-second checks produce the same sale per scenario.
Treating volume as units or lots gives the same modeled sale here. Modeled
overlay net is ₹1,206.18 ordinary / ₹1,128.26 adverse. The result is a
fixed-entry S proxy, with no broker depth or claim of native P21 exit parity.

## EN548 newly affordable received contracts (2026-11-28)

The identical 14:00:01 P21 cue could reserve ₹1,181.96 for one original
OTM lot, ₹2,498.80 for ATM or ₹4,791.09 for one ITM lot. Both ATM and ITM
refused later fills under their decision ceilings in both modeled arrival
scenarios, across the fixed-one and full-remaining quantities. Only the
OTM funded. Its equal-one C0 net is ₹313.51 / ₹326.44. Full allocation
returned ₹2,838.49 / ₹2,922.35 under the same deadline and one-date regime.
Affordability and causal same-day menu coverage still do not guarantee
execution. This result leaves ATM/ITM economics after entry unmeasured.

## EN547 effective P21 cap propagation (2026-11-28)

Candidate money and selection now reach the chooser, reserve and native
minute initial/add consumers. The full ordinary NIFTY replay funded ten call
and nine put initial orders, including six late initials above three lots.
Its largest order was 23 lots. NIFTY half produced three paid adds above
three lots per scenario. Published-rate legacy comparisons stay frozen.
Opening cash can fall below the prior permanent floors. There is a
₹10,000 maximum modeled session commitment including fees and pending buys.
No revised labels, candidate portfolio or faster P21 integration were
scored. The documented first two budget starts failed in validation before
accepted results; the v3 score preserves the same scope.

## EN546 shared-session P21 allocation (2026-11-28)

Full and half candidate allocations now flow through one confirmed FIFO
wallet on 109 NIFTY and 63 SENSEX common dated-cost sessions. The matched
one-lot diagnostic and exact legacy comparison are in BUDGET_ATTRIBUTION.md.
NIFTY full returned ₹14,308.65 ordinary / ₹14,047.14 adverse with the same
18 ordinary funded dates and more 2026 loss. Fresh NIFTY 2026 evidence is
absent and its exposed 2026 subtotal is −₹22,359.21 / −₹23,282.50. SENSEX
full returned ₹43,235.78 / ₹53,230.97 on the same six funded dates.
The result is economically important for sizing and concentration, with no
new signal or successor. A calibrated fraction remains unopened.

## EN550 matched trade-second exit freeze (2026-11-28)

Use the archived two-lot initial P21 purchase on November 17 in each arm.
Start once the original fill minute has completed. Three stop/trail clocks
share the same economic thresholds and first strictly later tradable-interval
fill contract. Adds are disabled in every lane. Treat volume as units and
as lots in separate sensitivities. Preserve adverse price and missing-sale
states. This narrower research overlay does not alter native P21 behavior.

## EN548 received contract comparison freeze (2026-11-28)

The unchanged P21 decision at 14:00:01 has three causal expressions.
The original one-lot reservation is ₹1,181.96, ATM ₹2,498.80 and first
ITM ₹4,791.09 under the same archived fee proxy. The old ticket would
refuse this ITM. Compare equal lots and then full remaining risk separately,
under shared causal C0 management. One exposed date sets the claim limit.

## Received-depth momentum controls (2026-11-28)

After the primary one-expiry pilot, freeze the registered LTP, ask and
clock-matched side controls and an explicit additional ₹5/order stress.
All controls buy and sell through the same later-depth dispatcher.
Regenerate friction-scaled activation under the fee stress because fees
define the trigger. This is sensitivity on already examined evidence.
It is not a new historical validation date or later parameter selection.

## Empty-journal budget validation correction (2026-11-28)

The amended P21 engine entered the score path under the second freeze but
the independent oracle raised on an empty confirmation journal. Check empty
days directly and invoke the existing oracle only when there are events, as in
the predecessor. The freeze smoke now includes full extraction of a zero-order
day for all profiles. No market score was accepted from either earlier freeze.
The exact strategy settings, cash contract, thresholds and counts are unchanged.

## EN551 Same-input native resolution comparison (2026-11-28)

Restricted to the same genuine trade-second archive and listed series.
November 17 has 3,647 fresh joint index/futures second clocks in 7,200,
660/720 ten-second end clocks and 109/120 minute end clocks under the
five-second endpoint rule. Only 12 of the ten-second joint intervals
contain observations in every leaf, and no joint minute does. November 9
shows the same afternoon counts in both snapshots. Partial and wrong-expiry
cases stay explicit, and November 19/23 are metadata only. These are
availability counts on matching inputs, separate from received depth or money.

## EN549 Causal second dispatch (2026-11-28)

On retained trade-seconds, November 17 supplies one fixed-feature E03.2
cue. One-, ten- and sixty-second dispatch wait 0, 9 and 59 seconds under
the declared one-second availability lag and phase-zero schedules.
The 12-minute feature history is held fixed. Finer EN523 crossing clocks
also differ from the next completed minute on six November 17 setups and
one partial October 27 setup. These are signal and availability observables.
The receipt neither assumes every second trades nor attaches broker latency
or a cash fill to a clock.

## EN537 Loss-check cadence on a matched purchase (2026-11-28)

For the same P21 contract and buy fills under the C0 pilot, minute-first
executable mark, fresh bid and two-observation stop checking have identical
orders within each arrival scenario. Every sale is the elapsed hold exit.
The net returns are ₹313.51 ordinary and ₹326.44 adverse. The one reached
position in each lane did not activate a loss exit under any policy.
This answers the C0 activation question. The exact native P21 loss-only
overlay with additions is not measured. There is no evidence of loss saved
or recovery cut from this cash result.

## EN523 No-pullback continuation (2026-11-28)

From 12-minute received-sample histories, raw E03.2 supplies one C0 cue
with +₹384.96 ordinary and a nonfill in adverse. The fresh no-pullback
crossing supplies eight cues with −₹441.12 / −₹556.86. Seven option-confirmed
crossings returned −₹506.11 / −₹556.86. This scope preserves the original
wall-clock ATR/efficiency and changes only the continuation cue before C0.
One adverse campaign fills for both alternatives. The ordinary pilot loses
both before and after modeled fees. Exact historic P21 and the P21 C0 control
are separately named and this exposed test does not justify replacing them.

## EN521 Executable bid momentum (2026-11-28)

The one-date C0 net was +₹666.04 / +₹997.61 for bid displacement,
+₹1,188.32 / +₹1,814.35 for persistence, and +₹335.66 / +₹997.61 for
underlying agreement. The adverse displacement and agreement fill
orders alias. Sustained displacement closed five trades in both arms,
with gross +₹1,446.25 / +₹2,073.50 and fees ₹257.93 / ₹259.15. Its
additional 1-second later/exchange-new observation can improve or harm
entry price. Different campaigns contribute to each result. Neither five
campaigns nor several variants on this exposed expiry measure repeatability.
No model, shared composition or prospective nomination opens from this alone.

## EN520 Fixed-cue opportunity lifetime (2026-11-28)

Thirty nonoverlapping same-contract cue episodes at the immediate clock
produced a supported later bid in all 30, with 14 reaching the +20% net
hindsight threshold. At ten seconds the counts are 19 and 8. At the next
completed minute they are 17 and 7. The fixed-clock random-side control
reached 12, 10 and 8 targets respectively. There is one P21 cue. Its
ten-second arm fails to fill, while the next-minute arm finds a later
marketable ask under the original ceiling. That is compatible with
nonmonotone repricing. The best later bids are oracle witnesses, never
scored trading exits or independent expiries.

## EN519 Quantity and fee amortization (2026-11-28)

The literal fast source stays gross-negative at one and two lots in both
arrival scenarios. One lot net −₹387.46 / −₹349.22, two lots −₹491.69 /
−₹462.43, and minimum fixed-fee-efficient lots −₹441.33 / −₹349.22.
The adverse efficient lane uses the same initial quantities as one lot.
Two lots reduce per-unit cost on shared executions but increase total
loss. Same premium caps are absent from this amended contract; real
available packet capacity and the one shared FIFO allowance still bind.
This size test is diagnostic for the literal rule, not for a different source.

## EN518 Reactive rise and first dip (2026-11-28)

One-sided price changes on a real bid can still produce churn after crossing
the spread. On November 17 the one-tick rise/first-dip rule earned gross
−₹84.50 / −₹97.50 before fees, then net −₹387.46 / −₹349.22 (ordinary/adverse).
Two-spread entry gave −₹362.00 / −₹349.22. The P21-context restriction also
lost, −₹188.26 / −₹313.11. Friction-sized entry and retreat gave +₹638.26 /
+₹479.02, on six and four closed campaigns. This is one exposed expiry.
The same-cue C0 controls gave +₹563.49 / −₹1,102.07 with changed subsequent
entries, illustrating management interaction. Costs, failed attempts,
packet witnesses and order clocks are retained separately. No booked
campaign had unresolved exposure.

## EN517 Fixed-feature reaction clocks (2026-11-28)

The archived P21 cue was available at 14:00:01. A one-second phase-zero
poll and immediate dispatch both act then. The 10-second scenario acts at
14:00:10. On the same known cue and 65 units, C0 net is ₹313.51 / ₹326.44
for immediate and one-second evaluation and ₹319.90 / ₹397.81 for collection
on the 10-second grid (ordinary / adverse arrival scenarios). Later entry
and elapsed-hold liquidation change actual price paths. The earlier clock
had no economic advantage on this reached example. This binds one archived
cue to counterfactual schedules; it measures no broker submit/ack latency,
does not emulate the running collector, and leaves native P21 exits intact
in the archived comparator.

## P21 budget bridge namespace correction (2026-11-28)

Both index score launches stopped before any accepted result because the
dispatcher referenced the FIFO bridge through economics45, which did not
export it. Import the existing bridge directly from economics43. The corrected
freeze keeps the identical assumptions, thesis counts and comparator. It now
runs the actual engine for every allocation profile on an empty-plan fixture
before freezing. The first freeze and the failed command outcome are retained.

## Amended P21 funding and trade-second clocks freeze (2026-11-28)

The budget path keeps P21 market intentions and old chooser predicates, and
passes the session's actual remainder to the chooser and FIFO dispatcher.
It compares full room, half upfront and a one-lot diagnostic against exact
legacy common dated-cost results. Initial and paid-add orders use one wallet.
This tests the candidate on minute proxies. It does not bind a budget-aware
P21 path to an independently supported fast entry or live engine.

The S study uses original trade-second, derived ten-second and minute
intervals on identical archives. The 12-minute source history is unchanged.
It compares eligibility, fixed-feature dispatch and fresh crossing counts.
Both reserved cohorts remain metadata only and no trade-bar depth is inferred.

## EN516–552 received-depth pilot freeze (2026-11-28)

The exposed November 17 NPZ has a received index, future and 82 registered
same-day option series. The fixed afternoon watch selects one OTM contract
per side causally. The new offline dispatcher binds explicit arrival, TTL,
capacity debit, full-premium reserve, flat deadline, and first-dip/C0 exits
before any new score. Counts are 3,893 raw tick cues and eight no-pullback
crossings. The scenario clocks and normalized tariff remain proxies.
The EN537 stop-cadence pilot starts from the P21 cue under C0; it does not
replace native P21 management. Shared ₹10,000 FIFO risk reaches this dispatcher.
The amendment's legacy P21 replay consumer changes are a separate study.

## EN516 inactivity anatomy (2026-11-28)

The unchanged E03.2 pure function agrees with the reconstructed first failure
on all 31,200 raw entry-window checks. On NIFTY only 107 clocks pass. Removing
efficiency alone would open 121 additional dates and removing pullback alone
would open 102. These overlaps are separate count-only counterfactuals and have
no modeled cash outcomes. The simultaneous-failure combinations, each date and
the raw episodes are in anatomy46.json. E03.2 uses archived trade-minute inputs
here, with no claim of live sampled-bar or execution parity.

The prior exact common dated-cost P21 order outcomes reconcile separately.
NIFTY ordinary has 84 no-thesis, five unexpressed-thesis, two nonfill and 18
funded dates. Adverse has three nonfills and 17 funded. SENSEX has 57 no-thesis
and six funded dates in each scenario. The receipt retains source, expression,
late-route proof, refusal and trace fields so account or execution restrictions
do not get counted as absent market signals. No candidate cash or source change.

## EN516 inactivity audit freeze (2026-11-28)

The Dev replay starts with a commit-bound source diagnostic. Compare raw
Production E03.2 first failures with separately reconstructed simultaneous
failures and single-gate activation. Reconcile P21 market intentions, legacy
expression and funded/refusal outcomes on the prior common dated-cost panel.
No new money score or runtime change is part of this stage.

## Persistent offline family tester (2026-11-28)

Dev includes `family-tester` configured for GPT-6.2 Sol, high, with a matching
personal installation. Its execution playbook preserves the shared research
history, simulation skill, causal replay, risk/cash reconciliation, checkpoint
and per-tested-family commit workflow. Installation/catalog checks and thirteen
packet tests passed. Agent definition only, no strategy runtime, configuration
migration or deployment. The active replay plan is EN516–552.

<!-- FAMILY_RESEARCH_AGENTS_20261128 -->
## Persistent family planner and independent verifier

Owner-requested Codex agents: family-planner (gpt-6.1-sol/high), family-verifier
(gpt-6.2-astra/high). Canonical definitions in .codex/agents; exact personal
copies installed under C:/Users/Urveesh/.codex/agents. Shared inheritance,
current state, prior-failure map, evidence rubric and bounded disagreement
workflow live in docs/agents/family-research/README.md and linked documents.

Agents must check current evidence, reject aliases/inert work, justify useful
experiments and distinguish hard defects from creative research preferences.
The planner may rebut with evidence. Green means worth a specified research
stage, never profit qualification or deployment. The current effective plan
remains amended EN516–552, 37 proposed families, with the shared session-risk
contract. No new market strategy was scored during agent setup.

Configuration/packet checks and documentation links verified; see
docs/agents/family-research/VERIFICATION.md for commands and limits. Installed
catalog supports both models/high effort. No actual LLM role trial was run;
CLI prompt-input does not expose discovery. New chats may be needed to load
roles. No global model/provider/permission/config change, push, deployment,
runtime/migration, provider/export, Production or normal-F&O change.

<!-- EXPIRY_AMENDMENT47_SESSION_RISK -->
## Owner amendment: session risk replaces fixed P21 ticket caps

2026-11-28 owner instruction: 30,000 own-cash wallet, at most 10,000 all-in
session loss shared by initial entries and additions. No fixed 2,500 candidate
ticket cap, inherited max-three-lot/one-third-cash clamp or permanent 22,000/
20,000 floor. Actual cash, whole lots, bounded fees and capacity still apply.
Historical controls remain unchanged. This overrides candidate capital rules
in the EN516–545 proposal and adds EN546–552.

Read docs/research/simulation/2026-11-28-expiry-budget-amendment/README.md and
AMENDMENT47.md first; families47.json is the effective 37-family proposal.
Tested allocation/elapsed-clock helpers are research scaffolding, not integrated
P21/runtime changes or profitable results. The retained Dev one-second snapshots
are explicitly usable for causal S replays with stated execution bounds;
they are not received-depth evidence or measured broker latency.

Local Dev amendment only. No new strategy score, acquisition/export, migration,
runtime/config change, push, deployment or Production/normal-F&O changes.

<!-- EXPIRY_PLAN46_EN516 -->
## EN516–EN545: actual inactivity, clocks and paid capture

Reviewed Dev e43e83d9; 65 mechanics tests and the accepted predecessor delivery
checks pass. P21 common NIFTY has 84/109 dates without an observed thesis.
Isolated unchanged Production signal on the older M panel first rejects
22,273/23,640 NIFTY checks for efficiency; this is a raw-input diagnostic,
not exact runtime bar parity. Production checkout schedules ten-second expiry
ticks and normal E03.2 decisions on completed minutes; subsecond replay delays
are not measured live latency. No new strategy or profit test was scored.

Read docs/research/simulation/2026-11-27-expiry-en516-plan/README.md, DIAGNOSIS46,
FAMILIES46 and PROTOCOL46. Thirty conditional families, max ninety primary
contrasts. Start with activity, actual clock support, the owner's literal fast
rule, economic size and opportunity lifetime. Open supported native mechanisms
only; do not fill a batch with aliases or missing-data failures. P21 is an
unqualified convex reference, not a majority-expiry income strategy.

Dev local review/proposal only. No runtime source/config, migration, acquisition,
recorder export, push, deployment or Production/normal-F&O changes.

<!-- EXPIRY_ROUND45_DELIVERY -->
## deliver verified EN501 through EN515 dispositions

Four tested-family results, 45 dispositions, 65 mechanics tests, 630,000 synthetic panels, 564 wallet order checks and 8,740 opportunity witnesses. P21 remains an unqualified reference and no prospective policy advanced. The checkpoint identifies every accepted freeze and local archive.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_EN505 -->
## record EN505 same-ceiling order alias

On the retained November 17 NIFTY expiry, the original limit and explicit immediate fresh-ask check produce identical one-lot orders under both arrival delays. No earlier-date continuation fit was supported.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_EN503 -->
## record EN503 reachable opportunity diagnosis

The all-clock route found modeled opportunities on many dates, with few at P21's observed side and timing. Attach cash-cost and clock witnesses, matched random controls, minute-delay sensitivity and one true received-depth diagnostic. No optimizer is nominated as a policy.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_OPPORTUNITY_V2 -->
## bind EN503 matched exit attribution

EN503 v2 distinguishes closed-before-target from changed entry clock, price or size only when archived order terms justify the category. The opportunity universe, thresholds, pricing and delay scenarios retain the initial freeze. EN502 exact controls are verified.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_EN502 -->
## record EN502 physical economics assurance

Full and common P21 histories match their retained controls order for order. The common NIFTY reference is positive overall and negative without its best day. Dated lot and source checks support the proxy, with unknown broker tariffs and volume units keeping the attested cash lane unavailable.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_EN501 -->
## record EN501 admission and evidence power

The earlier-funded-event gate can activate the NIFTY synthetic masks. At the 200-expiry horizon no sparse cash design reached the required power. The cash and paired-utility estimands remain separate, and no real qualification study opened.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_OPPORTUNITY_MECHANISM_FREEZE -->
## freeze EN503 opportunity and EN505 order comparisons

EN503 fixes one causal observed contract route, costs, thresholds, and separate minute/received latency profiles. EN504 inventory finds no complete ten-second market plus chooser clock on the matched November expiry. EN505 binds exact one-lot source and immediate-cross arms at the same ceiling. Value-fit prerequisites remain absent.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_ECONOMICS_V2 -->
## bind EN502 thesis diagnostic to engine

Pre-score inspection corrected the thesis diagnostic to use the existing engine lot-spec hook. The non-monetary smoke now visits every thesis dispatcher lane. The original score policy, cost controls and inputs are unchanged. Use economics-v2-freeze.json for scoring.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_ECONOMICS_FREEZE -->
## freeze EN502 dated P21 controls

EN502 binds identical original policy, actual-lot cohort, both fills, complete physical-unit and tariff ambiguities, both archived full/common controls, and separate fixed-order and regenerated fee stress. EN501 synthetic scoring and EN503 execution coverage are tracked separately.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND45_EVIDENCE_FREEZE -->
## freeze EN501 synthetic qualifications

EN501 fixes the cadence masks, independent synthetic effects and skew worlds, risk and utility estimands, error budget, and the 200-expiry power target. The inherited all-maximum bound and prior-only support check run before any synthetic score. EN502–503 remain next.

Dev offline expiry research, local Git. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_PLAN45_EN501 -->
## EN501–EN515 review and conditional research plan

Reviewed Dev `4a27b175`: predecessor delivery verification and all 53 mechanics
tests pass. Independently demonstrated two sparse-detection limitations: ten
required campaigns cannot fit the archived ten-date masks, and EN490's fixed
cash mixture cannot cross 40 in 200 maximal moderate wins. These findings do
not improve or invalidate historical market P&L. P21 remains an unqualified
source-specific research lead; NIFTY 2026 and concentration remain weaknesses.

Read `docs/research/simulation/2026-11-27-expiry-en501-plan/README.md`, REVIEW45,
FAMILIES45 and PROTOCOL45. Fifteen proposed families, max three primary contrasts
each; implement EN501–503 first, then at most two supported mechanisms. Missing
data leaves conditional families unopened rather than generating another batch
of nominal failures. No strategy score or forward hypothesis was run/qualified.

Dev review/proposal only, local Git. No migration, runtime/config change,
acquisition, new export, push or deployment. Production and normal F&O untouched.

<!-- EXPIRY_ROUND44_DELIVERY -->
## deliver verified EN486 through EN500 results

All 45 registered cells have dispositions in fifteen family commits. Fifty-three mechanics tests passed. Independent checks rebuilt 6,176 minute and 18 received order records, 1,450 shared-wallet events and 22 raw-ledger archive hashes. See REPORT.md and CHECKPOINT.md.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN500 -->
## record EN500 successor disposition

Retain audited P21, L and B references. Actual-volume proof, multi-date received outcomes and capable prospective evidence are absent. No integrated composition or qualification hypothesis advanced.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN494 -->
## record EN494 fitting observation masks

The planted cue could be learned at the frozen NIFTY B cadence with broader observable labels. The existing paid gate admitted none of the sparse candidates. The dense economic rule also admitted many null panels before inference.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN499 -->
## record EN499 management prerequisites

Native recorded management is an audited reference. Neither paid checkpoint policy had validated new information or reachable labels.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN498 -->
## record EN498 event feasibility

No authenticated release and receipt panel joined to later executable option outcomes. All three event fits remained unopened.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN497 -->
## record EN497 constituent feasibility

No retained synchronized dated-weight constituent and sector evidence joined executable option endpoints. None of the three fits ran.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN496 -->
## record EN496 sampled flow feasibility

At most one recorded expiry supplies both futures and same-expiry option depth. No causal earlier fit and subsequent paid test was supported.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN495 -->
## record EN495 option information feasibility

Received snapshots support at most one same-day expiry and no complete earlier fitting panel. All three model contrasts stayed unopened.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN493 -->
## record EN493 reserved shared wallet

Six index and pair diagnostics reconcile one FIFO wallet each. All three NIFTY pairs are negative without two best dates in both fills. SENSEX pairs do not improve P21. No composition was admitted.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN492 -->
## record EN492 received order comparisons

One recorded NIFTY expiry exercises all three order profiles. Source-limit B and L fill at short delay and lose. P21 source-limit fills at both delays. The first-ask profile changes fill selection and the refresh aliases realized cash on this date.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EXECUTION-FREEZE -->
## freeze EN492 received orders and EN493 shared cash

The three received-order profiles share the original November source clock and contract. The shared-wallet diagnostic binds half-day sleeve budgets, source ordering and jointly consumed capacity before scoring.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN491 -->
## record EN491 one-lot routing comparisons

The original route reproduced the one-lot reference. Both alternate P21 routes lowered modeled cash on both indices, and both lost on NIFTY. No route was selected.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN489 -->
## record EN489 separated thesis economics

Separating market intent exposed economically rejected opportunities. The changed B and P21 chooser admitted more NIFTY plans and reduced modeled cash in both fills. Dated-lot exact controls remained intact.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN490 -->
## record EN490 asymmetric evidence study

The asymmetric mean-zero null invalidated general sign-flip interpretation. Both frozen e-processes had no detections even on planted effects at the stated loss bound and cadence. No prospective qualification gate advanced.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN487 -->
## record EN487 November source recomputation

Native November 17 NIFTY trade bars generated three source plans from observed markets. Twelve raw-prefix rebuilds verified plan causality. P21 completed one minute-proxy campaign in both arms. B and L did not fill.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_LEARNING-FREEZE -->
## freeze EN494 observation mask study

The synthetic study binds immutable funded cadence, three fitting observation masks, chronological fit/offset/gate phases, and disjoint source-domain labels. Market transfer remains conditional.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_ROUTE-FREEZE -->
## freeze EN489 thesis and EN491 contract routing

Count-only screening bound typed market intents, effective options selection, separate economic refusal reasons, and the one-lot routing controls. The retained source settings and market intent were compared under both volume hypotheses before scoring.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN488 -->
## record EN488 physical economics sensitivity

Both volume proxies reproduced the same modeled orders under matching costs. The dated-cost P21 proxy remained positive in both arms after the declared fee stress. No physical volume or broker tariff attestation was recovered.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_RECORDED-RECOVERY -->
## rebuild EN487 causal tape prefixes

The first P21 causality check found incompatible shapes in precomputed signal arrays on shortened tapes. The replacement rebuilds ancestral preparation on each raw prefix and leaves signal thresholds and retained inputs unchanged.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_INFERENCE-RECOVERY -->
## correct EN490 exact sign draw orientation

The initial run rejected a matrix shape on a four-date cadence. No scores were emitted. The replacement freeze transposes exact sign enumeration and preserves all seeds, estimands and thresholds.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_INFERENCE-FREEZE -->
## freeze EN490 asymmetric inference checks

The two-policy error budget, all synthetic regimes, fixed mixture, and archive cadence masks are committed before inference results. The small skewed-null oracle gives expected evidence one.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_RECORDED-FREEZE -->
## freeze EN487 recorded-date source replay

The recorded-date preflight binds instrument and trade archives, exact B/L/P21 settings, warmup and observed menu coverage. A historical order on these dates is not required for source evaluation.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_ECONOMICS-FREEZE -->
## freeze EN488 physical economics sensitivity

The count-only activation pass bound both volume hypotheses, source settings, dated tariff components, and the five-rupee order fee stress for 109 NIFTY and 63 SENSEX dates.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_EN486 -->
## record EN486 native coverage repair

The canonical adapter reproduced zero legacy versus twenty normalized observations. The strict scan retained 44 complete ten-second bars on eight clocks across three dates. Full execution lifecycles remain unverified.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND44_NATIVE-FREEZE -->
## freeze EN486 native evidence repair

The implementation plan and parser freeze bind declared CSV layouts, completed-bar clocks, conflicts and expiry identity. Old receipts are unchanged.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_PLAN_EN486_500_REVIEW44 -->
## EN486–EN500 proposal after native coverage and economics review

Read docs/research/simulation/2026-11-27-expiry-en486-plan/README.md, REVIEW44.md
and FAMILIES44.md. Predecessor integrity and 41 mechanics tests were rechecked.
The independent review recovered twenty native positive-volume observations
missed by the opt/option schema distinction: eight distinct clocks on three
dates, not full executable wallet evidence. New-date source recomputation is
separate from old-order parity. P21/L remain distinct unqualified dated-lot
references; B is not assumed a universally profitable parent.

Fifteen bounded work families, maximum forty-five primary contrasts, proposal
only. No new trading policy scored, runtime change, provider call, export,
push, migration or deployment. The retired supported NIFTY candle-feature
search remains closed. Production and normal F&O are outside this scope.

<!-- EXPIRY_ROUND43_DELIVERY_MANIFEST -->
## normalize EN476 delivery manifest hashes

The post-commit integrity check found two worktree files with Windows line endings that Git normalized on commit. The delivery manifest now hashes the LF bytes that match their committed objects. Scores and family receipts are unchanged.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_DELIVERY -->
## deliver verified EN476 through EN485 results

Read the run's REPORT.md, delivery43.json and CHECKPOINT.md. All forty registered contrasts have a disposition in ten individual family commits. Forty-one tests passed; independent arithmetic covered 8,118 order or repricing records. No executable successor or prospective cohort was established.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN485 -->
## record EN485 successor disposition

The B archive and dated-economics sensitivity stand as modeled references. No independently eligible auxiliary and no complete executable baseline supported shared funding or prospective nomination. The three successor contrasts remain closed.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN479 -->
## record EN479 sparse gate power

All 16 synthetic partitions reproduced exactly after the integer overflow fix. Neither event-sized gate admitted under either historical NIFTY source. The legacy calendar gate was support-blocked in all 56 NIFTY source windows. A fixed-cue moderate effect was detectable at NIFTY cadence in the synthetic experiment.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_GATE_RECOVERY -->
## repair gate statistic integer overflow

The first historical EN479 evaluation emitted an integer-square overflow warning. The rejected result stays local. The statistic now casts to float64 before squaring or multiplying, and the test includes an explicit large int32 fixture. The gate code and comparison policy were re-frozen before rerun.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN478 -->
## record EN478 source management contrasts

The exact equal-quantity B exit overlay added ₹3,639.50 on 22 matched ordinary NIFTY campaigns. P21 had identical continuous NIFTY outcome amounts under both kernels. No composition advanced. The independent cash check passed on 1,472 orders.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN477 -->
## record EN477 known-answer and support results

All 4,000 dense planted panels and archive-paced sensitivities completed. Moderate power was 100%, rare-tail power was 98.2%, and the two null false-positive rates were 4.8% and 5.2%. Neither null confidence interval establishes the nominal ceiling. The archive-paced forecast gates admitted no synthetic effect.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN476 -->
## record EN476 dated lot effects

All 260 sessions have a lot-cohort mapping. On the matched FIFO NIFTY replay, B ordinary fell from ₹33,593.47 to −₹1,473.28 under dated lots with normalized charges. Actual broker terms and minute volume units remain unverified. The dated-lot P21 exposure earns positive full-history modeled net and loses on the 2026 NIFTY slice.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN484 -->
## record EN484 held-state prerequisite

The required EN482 and EN483 input hypotheses have no supported paid result. No held-state model or altered B exit was scored.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN483 -->
## record EN483 order-flow feasibility

Sampled quotes are present on two dates. They cannot support the registered causal, after-arrival flow test or establish aggressor-side trade pressure.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN482 -->
## record EN482 repricing feasibility

There is no received peer-option panel with thirty matched earlier expiry dates, complete tails and paired reference evidence. The four freshness/peer contrasts did not open.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN481 -->
## record EN481 constituent feasibility

The constituent study is data-blocked for the dated basket and fixed-basket variants. The current archive inventory contains no eligible synchronized point-in-time constituent join.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_EN480 -->
## record EN480 executable evidence coverage

Neither received archive overlaps the B/L minute calendar. Across 254 archived order observations, the supplied finer trade files contribute zero positive-volume exact strike/side matches in the modeled arrival minute. No native execution score was attempted.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_ATTRIBUTION_FREEZE -->
## freeze EN478 EN479 and native feasibility

Filled-order archival sale identity now resolves through the original position key. No monetary results were accepted from the rejected launch. The next freezes bind the exact two-lot FIRST_TRUE comparison, event-gate falsification, and archived B/L native clock inventory. Five additional attribution and gate tests passed. Commands and recovery are in the round checkpoint.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_ECONOMICS_FREEZE -->
## freeze EN476 dated contract sensitivity

The EN476 preflight maps 260 expiry dates, including 154 NIFTY dates with a different lot from the normalized tape. Nine official circulars are byte-hashed. The model holds raw volume units and brokerage unverified. The initial real-tape smoke exposed an uninitialized legacy cache after cloning; the accepted build isolates empty caches while preserving their expected attributes.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_ROUND43_PIPELINE_FREEZE -->
## freeze EN477 known-answer pipeline

The active implementation plan is in docs/research/simulation/2026-11-27-expiry-en476/PLAN.md. EN477 binds chronological fit, offset and economic gates, a received synthetic quote adapter, FIFO cash and family-wise selection test. Six mechanics checks passed before the freeze. Full simulation is pending.

Dev offline expiry research. Local Git only. Rollback is a Dev revert. No runtime settings or migrations.

<!-- EXPIRY_PLAN_EN476_485_REVIEW43 -->
## Expiry research review and EN476–EN485 proposal

Read docs/research/simulation/2026-11-27-expiry-en476-plan/README.md, REVIEW43.md
and FAMILIES43.md. Baseline da24b3c1 evidence integrity and 27 mechanics tests
were rechecked; independent cash arithmetic and selected reported amounts were
checked separately. No new successor is established. The next ten work families
resolve dated economics, whole-pipeline falsification, component attribution,
sparse gate power and native execution before conditional received-information
studies. The supported NIFTY aggregate-candle tuning branch remains retired.

Proposal only: maximum forty primary contrasts, not ten new independent alphas.
No new policy scored, provider call, export, runtime change, push or deployment.
Production and normal F&O were outside this Dev documentation/review scope.

<!-- EXPIRY_ROUND42_DELIVERY -->
## deliver verified EN461 through EN475 results

Read REPORT.md, delivery42.json and CHECKPOINT.md in docs/research/simulation/2026-11-27-expiry-en461. All 60 cells have a disposition and each family has a separate result commit. The 15:14 scheduling issue was resolved in masked M replay with earlier intent. No tested source qualified for the shared-wallet or prospective stage. The supported NIFTY candle-feature branch is retired.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN475 -->
## record EN475 successor eligibility

Exact B parity is retained. None of the exposed-history auxiliary books advances to a historical mixed-source evaluation. FIFO and value ranking were exercised on genuinely conflicting synthetic reservations.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN463 -->
## record EN463 within-session drift results

The chronological random-walk/AR trials did not establish a stable paid increment over matched static and EWMA controls. The positive NIFTY random-walk result is negative in both fills after removing two dates.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_MATCHED_FREEZE -->
## freeze earlier fixed-strike and B size controls

The menu now has an earlier-gated fixed-contract choice comparator. The B sizing control keeps archived B source, ticket, adds and management while requesting fixed initial lots through the FIFO research ledger.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_RETRY_AND_EXTRA -->
## freeze EN463 recovery and supplemental controls

The first AR optimizer reached its iteration limit. The completed random-walk evidence is retained; independent AR partitions keep the objective and use a larger deterministic budget. The matched EN461 full stress and independently trained separate-side controls have their own frozen runner.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN474 -->
## record EN474 pending fresh evidence

No prospective observations or policies were armed. Prior assumptions and minimum independent funded dates are documented.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN473 -->
## record EN473 batch fee and exposure results

Actual same-contract batches paid one fixed charge per order. Bigger fixed-intent totals coexist with increased premium exposure and a changed fill population.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN472 -->
## record EN472 partial native timing case

A single earlier NIFTY diagnostic intention matched genuine one-second bars. Missing exit coverage and the nonfill grid leave the result inconclusive.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN471 -->
## record EN471 cross-index synchronization limit

The two sealed expiry-minute panels share zero calendar dates. No synthetic cross-market join was used.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN470 -->
## record EN470 received release evidence limit

Required timestamped release payloads and synchronized option joins are absent. Surprise also lacks a prior consensus archive.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN469 -->
## record EN469 received quote evidence limit

The two sealed received sessions do not overlap the required fixed direct-net intent records. Value-cap policy funding remains untested.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN468 -->
## record EN468 constituent evidence limit

The sealed research inventory lacks the required matched constituent inputs and dated weights. No strategy money was scored.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN467 -->
## record EN467 shock event results

Neither four-sigma NIFTY direction cleared the earlier economic gate. The positive SENSEX gate-off continuation remains sparse and unsupported.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN466 -->
## record EN466 competing event results

The proposed gain-versus-damage models reached funded windows, with no positive later paired result among the primary variants.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN465 -->
## record EN465 contract menu results

Observed same-clock contracts reached a genuine paid test. Forty-minute NIFTY routing gains were smaller than its friction control, and SENSEX primary routing admitted no block.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN464 -->
## record EN464 side and direction results

The four primary forty-minute side variants show no paid benefit over the matched symmetric design. The transfer and controls are retained.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN462 -->
## record EN462 independent calibration results

The split SENSEX models earned small later gains on three to four funded days. Prequential variants and the matched same-ten controls lost. Removing two dates makes both split results negative.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EN461 -->
## record EN461 deadline results

The retained D40 intentions no longer miss the 15:14 hard arrival under a one-minute sale delay or loss of the first bid. A persistent absence of sale evidence still leaves a debit unresolved.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_EVIDENCE_FREEZE -->
## freeze native timing and input feasibility

The sealed minute panels share zero NIFTY/SENSEX dates. The only exact native strike/clock case located for a selected earlier forecast is the NIFTY D40 gate-off intention on October 27. The quote, news and constituent prerequisites are tracked separately.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_SECOND_FREEZE -->
## freeze bounded candle information and contract experiments

EN463/467, EN465, EN466 and EN473 have separate frozen offline runners, pre-money support inventories and causal mechanism fixtures. Read their freezes alongside parity42.json. Exact saved B/L and direct-net wallet paths were reproduced before the priority runs.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_ROUND42_PRIORITY_FREEZE -->
## freeze EN461 EN462 and EN464 priority tests

Read docs/research/simulation/2026-11-27-expiry-en461/PLAN.md and priority-freeze.json. The completed-bar clock, hard arrival deadline, calibration dates and side models are frozen. Four mechanics fixtures and the two upstream archives passed preflight.

Dev offline expiry research. No runtime settings, migrations, external publication or Production changes.

<!-- EXPIRY_EN461_475_PLAN42 -->
## EN461–EN475 research reset proposal

Read docs/research/simulation/2026-11-27-expiry-en461-plan/README.md, REVIEW42.md, FAMILIES42.md and PROTOCOL42.md. Fifteen proposed families / sixty primary variants, not scored. The independent review verified 79 delivery files, both archives and cash arithmetic, and reran 23 mechanics tests. Of the previous 88 cells, 24 were data/parent-blocked and 12 repair/oracle diagnostics. Direct-net SENSEX 20/40-minute admitted wallets match the decomposition controls; no successor is established.

The plan prioritizes deadline-safe exits, honest calibration and explicit side/physical-direction modeling. It distinguishes gate-off research from complete-policy admission, tests actual new information where available, deduplicates aliases and retires failed candle-feature branches. Own-cash ₹30,000 / max daily modeled loss ₹10,000 remain ceilings. Dev review/proposal only: no new strategy score, runtime/configuration/migration change, provider call, export, push or deployment. Production and normal F&O were not changed or freshly audited.

<!-- EXPIRY_ROUND41_R41_DELIVERY -->
## research: deliver verified EN446–EN460 expiry results

Read REPORT.md, LESSONS.md, CHECKPOINT.md and delivery.json in docs/research/simulation/2026-11-27-expiry-en446/. All 88 primary cells have a supported-stage outcome and each of the fifteen families has its own result commit. The archived baseline, independent verification, ATM controls and noncompeting shared-wallet replay supplied no forward nomination.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_VERIFIED_PRIMARY -->
## research: verify EN446–EN460 primary ledgers and comparisons

Independent acceptance checked 342,974 individual day records, 120,183 minute order prices/cash/fees, all 57 unresolved minute tranches, and 486 sampled payoff predictions. The paired output isolates fill selection from common fills and verifies the EN450 direct-control alias.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_COMPONENTS_FREEZE -->
## research: freeze ATM and prior recovery component controls

ATM controls use the same causal clocks and horizon-only outcome policy as EN450. The reference recovery comparison reruns the archived EN438 implementation exactly. The primary decisions stay sealed.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_MATCHED_DIAGNOSTICS_FREEZE -->
## research: freeze matched entry and ranking diagnostics

The companion diagnostics compare exact common tranches in oracle and waiting controls, reconcile flat-clock aliases, and fit gross rank using the identical earlier EN446 calendar.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN460 -->
## research: record EN460 shared-wallet outcomes

SENSEX EN450:0004 funded four dates in the same account as B. All eligible dates had zero B clocks. The later B campaign path was unchanged; priority arms were aliases and the reserved arms funded zero.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN460_NONCOMPETING_FREEZE -->
## research: freeze EN460 noncompeting shared-wallet follow-up

The initial fallback program halted before emitting a ledger because EN450:0004 met its standalone checks. Its earlier-approved SENSEX calendar has zero B clocks. Freeze the separate sequential account replay and test bid capacity, same-wallet charges, and later B changes.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN459 -->
## research: record EN459 session boundary outcomes

Real morning and later event clocks activated where data permit. No learned lane received outer funding, and the fixed-direction NIFTY controls lost.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN458 -->
## research: record EN458 batch sizing feasibility

Same-contract one-, two- and three-lot initial capacity was measured. Per-order fee amortization passed mechanics, but the required model admitted no outer replay.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN457 -->
## research: record EN457 reachable continuation outcomes

The fixed source fallback supplied some two-minute calibration for all tested fitting approaches across the eligible indices. No paired earlier increment cleared the funded gate.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN456 -->
## research: record EN456 complete campaign policy outcomes

The four bounded nested policies produced one small NIFTY later block apiece. None was profitable in both fills. SENSEX lacks sixty earlier fit dates.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN455 -->
## research: record EN455 waiting outcomes

Three price-cap lifetimes were tested through the first later fills and full cash. ACTIVE source calibration could not support any information-wait cell.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN454 -->
## research: record EN454 joint selection feasibility

All six joint menu cells were assessed for instrument availability and affordability. The registered payoff parent never opened, so no monetary menu comparison was run.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN453 -->
## research: record EN453 hurdle model outcomes

No regularized or shallow nonlinear hurdle admitted outer trades. The specified EN454/458 parent never cleared the economic gate.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN450 -->
## research: record EN450 payoff decomposition outcomes

SENSEX's 40-minute two-head book matched the simpler direct control trade for trade. Ordinary profit was top-two dependent, and delayed sales left unresolved exposure.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN448 -->
## research: record EN448 ordered path outcomes

NIFTY's 24-minute ordered lane produced a concentrated four-date positive result that failed entry delay. The central 12-minute source never admitted. Nonlinear SENSEX fit support was insufficient.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_MENU_INTEGRATION_FREEZE -->
## research: freeze EN454 EN458 and EN460 prerequisites

Joint expression and same-contract 1–3 lot capacities have separate feasibility checks. The six successor arms exercise shared-ledger simultaneous reservation conflicts. Historical integration requires a qualified auxiliary; the B-only reference remains distinct.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_LEARN_STRESS_FREEZE -->
## research: freeze payoff lane stress and exact reruns

Stress all payoff/control books with prior gate admissions, using their exact frozen actions. Independent buy delay, sell delay, spread, capacity, missing-bid and writeoff scenarios are specified.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_HELD_WAIT_POLICY_FREEZE -->
## research: freeze EN455 EN456 and EN457 policy tests

Information waiting uses earlier-only out-of-fold next-state values with original caps. Nested campaign rule search and continuation on fixed-source reachable states have separate support counts and frozen tests.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN449 -->
## research: record EN449 acceptance and rejection outcomes

All six traded-value transition cells lost under ordinary and adverse fills on both indices. Dated futures volume and point-in-time frozen boundaries were checked.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN447 -->
## research: record EN447 executable hindsight bounds

Exact B/L and central EN436/437 controls reproduced. Legal-exit and side ceilings are hindsight diagnostics under a one-lot expression. Their large differences include earlier capital release and cannot establish a forecast.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_SESSION_FREEZE -->
## research: freeze EN459 session boundaries

The EN459 event state matches central EN437 at identical clocks on all 260 dates. New clock windows are generated independently with dated coverage, explicit flat deadlines and fixed-direction/random controls.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_LEARN_FREEZE -->
## research: freeze EN448 EN450 and EN453 payoff lanes

Ordered and order-removed paths are evaluated on common eligible clocks. Registered shallow regions require earlier independent dates. Separate horizon-only erosion labels, time control and chronological funding predicates are frozen before scoring.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN452 -->
## research: record EN452 flow feasibility

The six flow cells are data-blocked. Snapshot volume/depth cannot establish execution-side events, and two archived dates cannot supply earlier depletion calibration.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN451 -->
## research: record EN451 quote feasibility

Two historical received-packet caches were inventoried and hashed. EN451's six cells are data-blocked because the sealed evidence lacks earlier eligible calibration dates and measured decision-to-order arrival timing.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_DETERMINISTIC_FREEZE -->
## research: freeze EN447 EN449 and price-wait replays

Freeze separates source-clock exit and side ceilings from the traded futures level state and fixed-limit waiting. Four lifecycle tests passed. New lanes use FIFO, the archived floors and minute arrivals with lagged capacity.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_EN446 -->
## research: record EN446 comparator and calibration outcomes

The repaired comparator replay reproduces old candidate predictions and gates. One SENSEX expanding 20-expiry calibration admitted its later five-date block, which lost in both fill models. Read EN446.md and repair-index.json.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_ROUND41_R41_REPAIR_FREEZE -->
## research: freeze EN446 comparator repair

The execution checkpoint lives in docs/research/simulation/2026-11-27-expiry-en446/. The committed repair freeze binds both original controls, six expanding-fit schedules, and the funded comparator tests. Monetary scoring is pending.

Dev expiry research only. No runtime settings, migration, push or deployment.

<!-- EXPIRY_EN446_460_PLAN41 -->
## EN446–EN460 expiry review and next-family proposal

Read docs/research/simulation/2026-11-27-expiry-en446-plan/README.md, REVIEW41.md, FAMILIES41.md and PROTOCOL41.md. Fifteen families / 88 primary variants are proposed, not scored. The review independently verified the old archive and cash arithmetic and reproduced a real baseline selector defect: its strict self-comparison kept the time/contract control in cash. Of 370 primary calibration windows, 351 were not profitable in both fills; all nineteen positive windows lacked the old ten-campaign support. No old candidate is rescued by the comparator finding.

Repair and diagnostic ceilings come first, followed by bounded sequence/payoff, genuine quote-information, whole-campaign and shared-wallet experiments. Unsupported or negative branches stop before integration. ₹30,000 own-cash wallet / ₹10,000 maximum modeled daily loss remain ceilings, not a required bet. Dev proposal only: no new trading score, runtime/configuration/migration change, provider call, push or deployment. Production and normal F&O were not changed; live runtime was not inspected for this proposal.

<!-- EXPIRY_EN436_445_MATCHED_CONTROL_RESULTS40 -->
## Additional matched control results

The component report now includes the residual-off EN438 single, EN441 fixed and unconditional holds, and EN442 fresh milestone controls. These leave the ten primary family verdicts unchanged. A fresh frozen EN87 rerun matched the original historical results on 197 dates for both fill summaries and both wallets.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN436_445_MATCHED_CONTROL_FREEZE40 -->
## Additional matched control freeze

The supplemental registry binds three controls from the proposal. It uses matched eligible dates for EN438's single residual-off comparison, original safety with fixed or unconditional holds for EN441, and fresh cash at observed sale milestones for EN442. The primary results and family commits stand.

Dev research only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_EN436_445_DELIVERY40 -->
## EN436–EN445 verified research delivery

Read docs/research/simulation/2026-11-27-expiry-en436/REPORT.md, CHECKPOINT.md, verification.json and delivery.json. The ten individual family commits resolve 56 registered cells at their supported stage. The audit checked 908 paths, 117,504 days, 41,567 entry exits and 248 sampled ridge predictions. Exact archived B and L reproduced on both indices.

No new prospective candidate. Friction-sized targets offered a few positive but concentrated books. Denser event timing lost after costs. Supported entry models remained below their earlier-date wallet admission criteria. The eligible FIFO auxiliary reduced NIFTY net on one noncompeting date. The report identifies incomplete controls and the sampled independent reconstruction scope.

Dev research only. Production at 55b5e942. No runtime configuration, migration, provider call, push or deployment.

<!-- EXPIRY_EN445_RESULT40 -->
## EN445 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN445.json. An auxiliary was eligible on one NIFTY expiry with no B decision clocks and reduced net under both fills. The ranked lane reverted to B; displacement by simultaneous intent remains untested.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN444_RESULT40 -->
## EN444 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN444.json. All primary chronological history and pooling lanes fit. Changed shadow rankings did not pass the earlier-date funding rule.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN443_RESULT40 -->
## EN443 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN443.json. Six NIFTY historical information arms fit and failed their sequential economics gates. Publication-age proof and valid SENSEX OI were unavailable.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN442_RESULT40 -->
## EN442 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN442.json. Both sides of non-atomic replacements were confirmed by the same FIFO journal. All rolled primary books lost under both fills.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN441_RESULT40 -->
## EN441 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN441.json. NIFTY had four reachable windows per fill; SENSEX had none. A joint-arm learned keep policy was never enabled.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN440_RESULT40 -->
## EN440 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN440.json. Deterministic routing ran. The positive SENSEX B-clock case is an ITM2 alias and loses its ordinary gain after two winners. Learned route calibration support was unreachable.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN439_RESULT40 -->
## EN439 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN439.json. All primary chronological fits ran. No window passed both prior sequential wallet gates.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN438_RESULT40 -->
## EN438 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN438.json. Residual recovery reached fixed-contract and non-atomic pair economics. Every primary cell lost in at least one fill arm, so no funded pair schedule was opened.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN437_RESULT40 -->
## EN437 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN437.json. Intrinsic-time confirmation expanded decision coverage. Later fillable moves did not cover paid losses across both fills.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN436_RESULT40 -->
## EN436 research outcome

Read docs/research/simulation/2026-11-27-expiry-en436/family-results/EN436.json. Smaller attainable targets paid on some dates. Robust after-cost improvements over the matched half-premium control did not survive concentration and fill checks.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN436_445_PORTABLE_FREEZE40 -->
## Frozen source bytes

Tracked experiment scripts now preserve the exact working bytes bound by the pre-score receipts. The only staged source byte change restores the terminal Windows CRLF stripped by Git in the initial commits. The verified scoring inputs and results do not change.

Dev research only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_EN445_INTEGRATION_FREEZE40 -->
## EN445 eligible-wallet replay freeze

The earlier-date gate opened on one 2025 NIFTY expiry with no B decision clocks and on zero SENSEX dates. The matched continuous FIFO replay carries actual liquid cash, vault and protected allowance across that day and subsequent B dates. No historical clock can exercise competing-source displacement. The ranker variant uses B fallback in the absence of an economically admitted value head.

Dev research only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_EN438_443_COMPONENT_FREEZE40 -->
## Recovery, routing, continuation, roll and option-information freeze

The component experiment files register all EN438 and EN440–443 cells. EN438 uses earlier-date fixed-contract changes and separate pair confirmations. EN440 and EN441 carry explicit source-domain eligibility. EN442 uses the same FIFO journal for the starter and any replacement. Twenty-four historical option-information tests passed before the EN443 transfer. Its paired archive hashes and supported point-in-time NIFTY observations are recorded. The EN445 parent eligibility recipe is fixed in the roll-and-wallet freeze.

Dev research only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_EN439_444_CONTROL_CORRECTION40 -->
## Shared-model control correction

The first forecast score stopped after seven NIFTY case files. EN444's shared time/contract control had four columns but the shared design assumed index-path columns. The repaired freeze binds valid shared interactions and index-specific control groups. The first attempt is retained. Full-model features and thresholds are unchanged.

Dev research only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_EN439_444_FREEZE40 -->
## EN439 and EN444 forecast freeze

Counts-only preflight checked dense and reachable event support in 32 NIFTY and five SENSEX chronological windows. The six rupee-value and four training-history hypotheses bind fixed features and regularization, the time/contract control, known fees, separate earlier-date calibration and a sequential wallet admission test. Forecast scoring follows this commit.

Dev research only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_EN436_437_EMPTY_CORRECTION40 -->
## Empty-day verification repair

The first score stopped before writing any ledger because the inherited independent oracle could not read an empty journal. The corrected entry freeze adds the exact empty-day accounting case and a regression under both mandates. It preserves v1 receipts and all scoring rules. Five mechanics tests passed before rescoring.

Dev research only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_EN436_437_FREEZE40 -->
## EN436–EN437 execution freeze

The Dev research folder docs/research/simulation/2026-11-27-expiry-en436 contains the executable action/exit contract, counts-only activation, exact fresh B/L parity and four mechanics tests. The new secondary book uses known completed observations, next-open fills and prior completed volume for capacity. Its EN421 one-slot wallet and explicit exit policies leave archived B isolated.

Data are exposed development history. No runtime configuration, migration, live provider, push or deployment.

<!-- EXPIRY_EN436_445_PROPOSAL40 -->
## EN436–EN445 proposal after the EN421–EN435 review

Read docs/research/simulation/2026-11-27-expiry-en436-plan/README.md, REVIEW40.md,
FAMILIES40.md and PROTOCOL40.md. Ten proposed families contain 56 finite primary
variations. No new candidate was scored. Review independently verified 68 delivery
files, 648 archive members, 1,162 fit chronologies and cash arithmetic across
93,414 orders / 182 accepted books; eight existing mechanics tests passed.

New descriptive findings: EN431 never had enough prior source dates/actions to
fit, and most examined ITM half-premium-target actions timed out. The proposal
separates economic target scale, entry timing/information, marginal exit value
and shared-wallet opportunity cost. Previously exposed dates remain development
evidence; no replacement of B is qualified by this planning task.

Dev research/documentation only. No runtime/configuration/migration change,
provider call, Production modification, push or deployment. Existing unrelated
working edits and other agents' local commits are preserved.

<!-- EXPIRY_EN421_435_DELIVERY39 -->
## EN421–EN435 expiry research delivery

Read docs/research/simulation/2026-11-26-expiry-en421/REPORT.md, CHECKPOINT.md, verification.json and delivery.json. All fifteen families have separate outcome commits covering 76 structural cells at their feasible stage. Corrected funded replays verified 182 accepted books, 2,106 paths, 93,414 order prices and 550,326 mark pairs. The 648-file local archive restored and decoded successfully.

No B successor qualified. The EN421 downside proof passed without adding campaigns in the matched replays. Higher-delta SENSEX and first-passage cases were positive on a few modeled dates and failed robustness checks. The NIFTY equal-cap result was driven by sizing and concentrated tails. Conditional data and support gates, partial coverage and remaining controls are listed explicitly.

Dev research only. Production remains on 55b5e942. No live configuration, migration, provider call, push or deployment.

<!-- EXPIRY_EN435_RESULT39 -->
## EN435 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN435.json. The earlier-date parent gate opened on zero dates. All six cells reduce to documented B or capital-only fallback lanes.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN434_RESULT39 -->
## EN434 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN434.json. The accepted archives lack official first-received event versions and prior recorded consensus.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN433_RESULT39 -->
## EN433 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN433.json. The accepted archives lack sufficient point-in-time constituent weights and synchronized component data.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN432_RESULT39 -->
## EN432 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN432.json. The accepted archives lack the synchronized received futures and option order-flow history needed by the four cells.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN431_RESULT39 -->
## EN431 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN431.json. The source-triggered expanded action panel could not support any of the six path fit and calibration contracts.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN430_RESULT39 -->
## EN430 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN430.json. The competing-shock models ran on earlier dates. All six primary cells selected cash at the joint economic threshold.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN429_RESULT39 -->
## EN429 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN429.json. The verified minute panel holds only same-day expiry symbols. All six next-expiry cells remain at the data gate.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN428_RESULT39 -->
## EN428 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN428.json. All four pair models stayed below the earlier-date economic gate. Pair affordability, separate fills and unbalanced leg unwind were exercised.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN427_RESULT39 -->
## EN427 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN427.json. The strongest fresh-leg results came from one or two funded dates per fill. FIFO release and matched contract/exit arms are recorded.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN426_RESULT39 -->
## EN426 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN426.json. The corrected midday source used the strict 151-date NIFTY morning cohort. The strongest ordinary wallet reversed sign under adverse fills.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN425_RESULT39 -->
## EN425 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN425.json. The corrected opening window used 151 NIFTY sessions in 2023–25. Active primary opening approaches lost under both fills, and one case produced no funded trade. SENSEX morning data remain unavailable.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN424_RESULT39 -->
## EN424 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN424.json. Range, rejection and VWAP mechanisms reached the funding path. None of the six primary cells was positive under both fills in either index's PRIMARY wallet.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN423_RESULT39 -->
## EN423 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN423.json. One SENSEX first-passage setting reached the funded test on six dates. Both release modes were positive under both fills and lost after excluding the two best dates.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN422_RESULT39 -->
## EN422 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN422.json. Both source contexts and the corrected six-cell contract/exit matrix completed. SENSEX one-lot ITM premium management was positive under both fills and reversed under one-minute entry delay.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN421_RESULT39 -->
## EN421 research outcome

Read docs/research/simulation/2026-11-26-expiry-en421/family-results/EN421.json. The event ledger passed the independent worst-case proof. Capital release produced no additional campaigns in the two tested sources. A SENSEX two-slot active comparison changed one ordinary path.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EXPLICIT_EXIT_CORRECTION39 -->
## Explicit new exit-domain correction

The EN423 funded replay stopped when a SENSEX exit disagreed with its action label on July 30, 2026. The inherited post-decision B overlay could still emit HOLD_VALUE29 on nominal index, structural and first-passage policies. Earlier indexes and files remain available as rejected mixed-policy evidence. The new freeze preserves the B premium branch and runs custom exits through only their registered domain. The exact day regression recovered three matching label paths before rescoring.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN425_CLOCK_AND_EN423_FILTER39 -->
## Early-session adapter correction and first-passage wallet gate

The original first-pass structural index is preserved. The inherited late-only plan builder rejected morning and some midday events before admission. The isolated early-session binding uses explicit clocks with the same contract and exit rules. New coverage and funded fixtures are sealed in structural-clock-freeze.json. The one earlier-data-screened SENSEX EN423 case binds 33 actions across six evaluated dates in filtered-wallet-freeze.json. Continuous replay follows this commit.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN423_428_430_431_FREEZE39 -->
## EN423, EN428, EN430 and EN431 forecast freeze

Read FORECAST_CONTRACT.md and forecast-freeze.json in docs/research/simulation/2026-11-26-expiry-en421. Four tests passed, including exact target-policy label matches to actual minute replay, non-atomic pair fill/unwind and future-mutation checks. The forecast registry binds twenty-two cells, earlier-only fits, separate calibration, cash and matched economic controls. Scoring follows this commit.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN424_427_FREEZE39 -->
## EN424–EN427 structural replay freeze

Read structural-freeze.json and structural-preflight.json in docs/research/simulation/2026-11-26-expiry-en421. The stamped rule and contract bindings cover 84 lanes across range, opening auction, midday and fresh trend legs. Uses round-37 verified futures volume and the strict morning eligibility mask. The preflight stores actions and coverage, with no strategy profit summaries.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN421_422_REFREEZE39 -->
## EN421–EN422 replay receipt correction

The first scoring process exited with a KeyError while exporting a B paid-add position. Its two complete files remain in the first local directory. The archived addition record has no initial-only action metadata. EN421 now exports that field as null while retaining its order journal, contract, clocks and fees. EN422 continues to require the exact bound action. Eight tests passed, including an actual archived paid addition. The first-freeze-v2.json receipt registers the correction before the new score.

Dev research only. Entry, exit, funding rules and the raw ancestor were preserved. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN421_422_FREEZE39 -->
## EN421–EN422 replay freeze

Read docs/research/simulation/2026-11-26-expiry-en421/CHECKPOINT.md, first-preflight.json and first-freeze.json. Seven mechanics tests passed. The dispatcher, six release/concurrency cells, both EN422 source contexts, contract/exit matrix and equal-cap no-add controls are registered. The inherited B lane matched 520 complete independent day records, and all 260 minute tapes agree with the frozen prior evidence. Scoring follows this commit.

Dev research only. The protected floor, independent exit escrow and intraday-profit quarantine are explicit in this research replay. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN421_CAPITAL_PROOF39 -->
## EN421 archived replay development

Read docs/research/simulation/2026-11-26-expiry-en421/CHECKPOINT.md. The standalone integer-paise ledger passed four tests, including independent reconstruction of 19,515 transitions across 1,200 seeded sequences. This establishes the modeled liability bound for the tested confirmation and fee contract. The execution adapter, exact B control comparison and monetary tests are pending.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN421_PLAN39_RAW_LOGS -->
## November 26 investigation evidence integrity

The EN421–EN435 proposal remains planning only, with the completed diagnostic/verification in docs/research/simulation/2026-11-26-expiry-en421-plan. Raw CRLF console logs are preserved byte-for-byte and declared binary Git artifacts; no diagnostic data, source hypotheses or results changed. Full proposal whitespace, committed-file hashes and preserved guide tails are checked at this follow-up. Dev only; no runtime change, push or deployment.

<!-- EXPIRY_EN421_PLAN39 -->
## November 26 expiry opportunity investigation and next fifteen families

Read docs/research/simulation/2026-11-26-expiry-en421-plan/README.md, DIAGNOSIS39.md, CAPITAL39.md and FAMILIES39.md. This is a diagnostic/proposal, not fifteen scored strategies. EN421–EN435 has 76 finite primary architectural cells plus controls. New investigation confirms rare participation, after-cost/payoff mismatch and the difference between irreversible turnover commitment and a provable maximum-loss controller. Current panel has practically affordable ITM contracts at ₹10000 that could not fit the old ₹2500 ticket; this is feasibility, not proven alpha.

Next development: prove the separate EN421 capital invariant, then test EN422's contract/exit-domain factorial before more selectors. NEXT/Q/X/N families require actual point-in-time evidence and no synthetic substitutes. Keep B/normal F&O/Production unchanged. No new candidate qualified, acquisition, provider call, Production export, push or deployment occurred. Preserve old source/receipts and unrelated working edits.

<!-- EXPIRY_EN411_DELIVERY38 -->
## November 26 ten-family research delivery

Read docs/research/simulation/2026-11-26-expiry-en411/README.md, REPORT.md and LESSONS38.md. All EN411–EN420 families (40 cells plus B/two controls) completed; 86 accepted V3 books, 516 wallet paths, 13 mechanics tests, 14 fresh-process reruns and archive decode/restore passed. Supplemental checks rebuilt 3,223 arrival-damage conditions and 3,205 effective fee/quantity conditions. The accepted code freeze is c6b756d2; final index ledger-index-v3.json. Both adapter corrections and earlier outputs are preserved.

No successor passes. EN413:0004 improves B by ₹824.63 ordinary / ₹883.09 adverse in the PRIMARY NIFTY wallet, entirely from one July 21 2026 date; it is a research hypothesis, not promotion. Larger sizing increases profit and drawdown. Review38 and the trade case preserve both wins and failed comparisons. Runtime source/configuration/migrations unchanged; Dev/local commits only, no provider calls, push or deployment. Production and normal F&O were untouched by this work.

<!-- EXPIRY_EN411_FREEZE38_V3 -->
## November 26 effective-quantity research correction

Read docs/research/simulation/2026-11-26-expiry-en411/RECOVERY_V3.md and freeze-v3.json. V2 results and verification are preserved. The EN412 fee rule must size at B's effective 1% order limit, rather than the raw picker's 8% limit. V3 corrects this implementation mapping, adds integer-boundary and independent fee/arrival checks, and retains all hypotheses/parameters/pass rules. No historical successor or prospective qualification is claimed. Dev only; no runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN411_FREEZE38_V2 -->
## November 26 EN411 source-binding recovery

Read docs/research/simulation/2026-11-26-expiry-en411/RECOVERY_V2.md and freeze-v2.json. The first attempt was stopped before inspecting new profit summaries because the archival reference dispatcher resets altered entry settings. Original source/partial ledgers are preserved. V2 explicitly binds the EN411 source and tests real event differences plus central B parity; other policies and all pass rules are unchanged. Dev research only; no runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN411_FREEZE38 -->
## November 26 EN411–EN420 research implementation

Read docs/research/simulation/2026-11-26-expiry-en411/PLAN.md and freeze.json. Ten finite follow-up families challenge B's entry boundary, transaction economics, pending-signal age, damage, continuation, tails, retries and risk. The previous conditional reserve was explicitly revised; missing quote/model evidence is not invented. Research source/tests are frozen before new scores. No successor or prospective qualification is claimed. All work is Dev only; no runtime configuration, migration, push, provider call or deployment.

<!-- EXPIRY_DELIVERY37 -->
## November 26 round 37 research delivery

Read docs/research/simulation/2026-11-26-expiry-en381/REPORT.md, family-status.json, and CHECKPOINT.md. All 30 families have individual outcome commits covering their 128 planned cells. Sixteen reached monetary replay, three finished action-level diagnostics, and eleven have data or support gates or fixed-control reuse. The 1,320-member work archive passed verification and representative restore.

No EN409 or EN410 PRIMARY wallet beat B under either fill model on its matched index. EN407 raised the modeled NIFTY result through size with greater drawdown and concentration. The seven data-blocked families and the outstanding controls and reconstruction limits are recorded in the report. Reserved EN411–420 slots remain closed.

Dev research only. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN410_RESULT37 -->
## November 26 EN410 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN410.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN409_RESULT37 -->
## November 26 EN409 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN409.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN408_RESULT37 -->
## November 26 EN408 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN408.json. FIXED_CONTROL_REUSED. The exact-quantity adaptive model is unavailable on the supported B/L domains. Equivalent fixed-cap controls are scored.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN407_RESULT37 -->
## November 26 EN407 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN407.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN406_RESULT37 -->
## November 26 EN406 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN406.json. BLOCKED_SUPPORT. B cannot satisfy policy-domain support. New-source marginal labels remain unbuilt.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN405_RESULT37 -->
## November 26 EN405 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN405.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN404_RESULT37 -->
## November 26 EN404 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN404.json. BLOCKED_SUPPORT. Earlier B-held states cannot satisfy the training and calibration date support.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN403_RESULT37 -->
## November 26 EN403 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN403.json. ACTION_DIAGNOSTIC_FAIL. Fitted top-ranked one-lot groups lost under both fill models. The funded-model path stays gated.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN402_RESULT37 -->
## November 26 EN402 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN402.json. ACTION_DIAGNOSTIC_FAIL. Fitted top-ranked one-lot groups lost under both fill models. The funded-model path stays gated.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN401_RESULT37 -->
## November 26 EN401 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN401.json. ACTION_DIAGNOSTIC_FAIL. Fitted top-ranked one-lot groups lost under both fill models. The funded-model path stays gated.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN400_RESULT37 -->
## November 26 EN400 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN400.json. PARTIAL_COVERAGE. 151 complete NIFTY opening windows were scored. SENSEX had none.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN399_RESULT37 -->
## November 26 EN399 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN399.json. BLOCKED_SUPPORT. The fixed EN381:0002 action domain did not support an earlier-date fit.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN398_RESULT37 -->
## November 26 EN398 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN398.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN397_RESULT37 -->
## November 26 EN397 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN397.json. BLOCKED_DATA. Public OI values in the tape do not establish publication age.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN396_RESULT37 -->
## November 26 EN396 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN396.json. BLOCKED_DATA. No historical basket clocks matched to received futures and option depth.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN395_RESULT37 -->
## November 26 EN395 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN395.json. BLOCKED_DATA. One received option-depth case does not provide the required independent expiry dates.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN394_RESULT37 -->
## November 26 EN394 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN394.json. BLOCKED_DATA. The observed quote case has option depth and candle futures context. Historical received futures depth is unavailable.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN393_RESULT37 -->
## November 26 EN393 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN393.json. BLOCKED_DATA. No sealed official payload, first receipt, and revisions at the required event support.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN392_RESULT37 -->
## November 26 EN392 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN392.json. BLOCKED_DATA. No sealed dated sector/component weights and receipt history.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN391_RESULT37 -->
## November 26 EN391 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN391.json. BLOCKED_DATA. No sealed point-in-time weighted components at the required independent-date support.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN390_RESULT37 -->
## November 26 EN390 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN390.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN389_RESULT37 -->
## November 26 EN389 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN389.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN388_RESULT37 -->
## November 26 EN388 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN388.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN387_RESULT37 -->
## November 26 EN387 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN387.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN386_RESULT37 -->
## November 26 EN386 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN386.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN385_RESULT37 -->
## November 26 EN385 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN385.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN384_RESULT37 -->
## November 26 EN384 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN384.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN383_RESULT37 -->
## November 26 EN383 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN383.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN382_RESULT37 -->
## November 26 EN382 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN382.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_EN381_RESULT37 -->
## November 26 EN381 research receipt

Read docs/research/simulation/2026-11-26-expiry-en381/family-results/EN381.json. SCORED. All economics use the sealed exposed Dev inputs.

Dev research only. The shared executable freezes remain the replay record. No runtime configuration, migration, push or deployment.

<!-- EXPIRY_CHECKPOINT37 -->
## November 26 round 37 checkpoint for compaction

Read docs/research/simulation/2026-11-26-expiry-en381/CHECKPOINT.md for verified outcomes, policies, commit identities, active shared-wallet v2, and the per-family results commit workflow. Resume using the preserved output and committed sources. The user requested a separate results commit for each family where possible.

Dev research only. No configuration, migration, push or deployment.

<!-- EXPIRY_PORTFOLIO37_V2 -->
## November 26 round 37 shared-account recovery freeze

PORTFOLIO_RECOVERY.md records the first paired-label score exit. The parent-add handler was checking auxiliary quota against its filtered campaign view. The v2 helper applies B's existing access to total remaining risk before calculating auxiliary quota. Its callback fixture includes a prior auxiliary bank fill. The original attempt and archive remain preserved.

Run the corrected v2 shared-wallet score with the same registered options and source universe. Dev research only. No configuration, migration, push or deployment.

<!-- EXPIRY_PORTFOLIO37 -->
## November 26 round 37 shared-account freeze

PORTFOLIO_PLAN.md and portfolio-freeze.json bind the EN409/410 reserve schedules, exact fixed B-plus-auxiliary profile, prior-only selector, available source universe, and three historical cash controllers. The pre-money fixtures checked archived B reproduction, scheduler restart and invariance to changing today's outcome. The paired label ledger and selection keys are date-scoped.

Keep the historical evidence lanes intact. Eligibility inside a day uses its past only. This is an isolated Dev research replay with no runtime, configuration, schema, push or deployment impact.

<!-- EXPIRY_BATCH_STRESS37 -->
## November 26 round 37 batch diagnostics and spread stress

BATCH_AND_STRESS.md records the execution-only switch from the slow serial forecast to workers using the frozen v2 models and labels. Finished serial prediction files are retained, and remaining cells run unchanged. The supplemental stress arm doubles the adverse spread component across the original source registry.

The independent order and mark audit passed for the core source farm, including 1,122,925 paired low/close marks. The content-addressed 260-session label build completed. Dev research only. No configuration, migration, push or deployment.

<!-- EXPIRY_RESIDUAL37 -->
## November 26 round 37 option residual freeze

RESIDUAL_PLAN.md and residual-freeze.json bind EN398's 5/10-minute same-strike bid-path model, lagged date support, matched 75th-percentile thresholds and persistence controls. Counts and prefix checks passed on the minute evidence. The evaluation uses the original contract picker and normalized bar bid proxies.

The earlier B, L, P21 and V0 references also reproduced by complete-record equality on twelve minute/controller books. An ancestral NIFTY E03.2 daily parity check passed under three fills. Dev research only. No configuration, migration, push or deployment.

<!-- EXPIRY_MODEL37_V2 -->
## November 26 round 37 action-label serialization recovery

The first label worker exited on an inherited NumPy feature array before any monetary result was read. MODEL_RECOVERY.md records the cause. The v2 freeze binds equivalent list serialization and funded, nonfill and unresolved gzip round-trip tests. The first freeze and local failed attempt remain available. Rerun the full label worker and forecast diagnostics from v2.

Dev research only. No feature values, market inputs, runtime settings, migration, push or deployment changed.

<!-- EXPIRY_MODEL37 -->
## November 26 round 37 action-label and forecast freezes

MODEL_PLAN.md, model-freeze.json and forecast-freeze.json bind the one-lot three-minute candidate grid, EN381:0002 direction events, six explicit horizon/barrier payoff policies, chronological fit windows, 16 features, and the EN399/401/402/403 estimators and controls. The actual label path passed funded, nonfill and unresolved fixtures for every policy in both index cohorts. Forecast fixtures checked insufficient support, chronological isolation and the boost, analogue and hazard paths.

Retain action labels, economics and calibration diagnostics separately. The adaptive outputs in this slice are action diagnostics before portfolio scheduling. Dev only. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_MORNING37 -->
## November 26 round 37 morning replay freeze

MORNING_PLAN.md and morning-freeze.json register EN400's opening-drive sequence on the contiguous morning cohort with dated futures volume. Coverage admitted 151 NIFTY sessions. SENSEX has zero complete morning sessions for this comparison. Use the frozen NIFTY cohort for the matched B comparison and retain every excluded date in the receipt.

All evidence is pre-existing Dev data. No runtime, configuration, migration, push or deployment.

<!-- EXPIRY_VOLUME_BOOK37 -->
## November 26 round 37 futures-volume and existing-book freezes

Read VOLUME_PLAN.md and BOOK_PLAN.md in docs/research/simulation/2026-11-26-expiry-en381. An exact-OHLC read-only join to two sealed Dev exports validates dated minute futures volume across 197 NIFTY and 63 SENSEX dates. EN386 and EN389 use earlier-date time-bin medians and now have count-only eligibility. EN405 tests the actual B policy with the winner-stall overlay. EN407 replays fixed B/L contract and quantity contrasts under the old controllers and AUTHORIZED10.

The first source slice completed and its independently reconstructed order accounts passed. Keep results and later-stage eligibility separate. EN404 is support-blocked under the registered rolling window. The best prior B fit window has six funded NIFTY dates and three SENSEX dates. Dev research only. No provider, runtime, configuration, schema, push or deployment changes.

<!-- EXPIRY_REPAIR37 -->
## November 26 round 37 archived-policy correction freeze

Read docs/research/simulation/2026-11-26-expiry-en381/REPAIR_PLAN.md and repair-freeze.json. In the separate correction wrapper, the real EN376 runner dispatcher checks model support before rounding and EN376–378 V0 explicitly carries its barrier policy. Exact selected-day parity passed on 120 archived case/index books. The correction compares both ordinary and adverse independent-session paths and reconstructs linear predictions from frozen coefficients.

Keep the round-36 ledgers and round-37 entry freeze intact. The replay uses local Dev evidence and has no runtime or deployment impact. Nothing pushed.

<!-- EXPIRY_FREEZE37_A -->
## November 26 round 37 offline entry freeze

The new Dev research slice is in docs/research/simulation/2026-11-26-expiry-en381. Read FREEZE_NOTE.md, phase0.json and freeze.json for the implemented eight source families, explicit policies, controls, eligibility counts and evidence gaps. The suite passed eight actual-path tests. The 197 NIFTY and 63 SENSEX minute sessions are exposed research with normalized lots, fees and execution. Historical ranking and shared-account families await their earlier-date evidence and exact action labels.

Run the sealed score once, then verify raw orders and publish all results before any continuation or allocation decision. EN376–378's separate intended-policy repairs passed fixture checks and still need archived-case replay. The 315-module runtime atlas was regenerated with the same content. Dev only. No runtime configuration or migration, push or deployment.

<!-- EXPIRY_PLAN37 -->
## November 26: round-36 audit and next thirty expiry families proposed

Read `docs/research/simulation/2026-11-26-expiry-en381-plan/README.md`, REVIEW37.md, FAMILIES37.md, CONTRACT37.md and PROTOCOL37.md. Proposal only: EN381–EN410, 30 families/128 finite variations before explicit controls/contexts/stress. EN411–EN420 are ten conditional later slots, not a preselected successor.

Bounded review at 50de1d2a: all 20 source, 3 receipt and 402 input hashes match; all 1,221 main and 4,896 stress ledger hashes match. Existing 18 mechanics tests rerun PASS without replacing old receipts. Selected B/L bank and wallet totals reconcile. This is not a full fresh independent reconstruction of all prior trades/models.

Actual common-calendar B ordinary NIFTY 2026 is +9,421.27, L +1,994.49. Round36's new forecasters have no demonstrated after-cost edge. Correct intended-policy support ordering and EN376–378 policy keys in a separate lane; preserve old results. Model-driven bank checks omit 302 value decisions. The report's claim of 154 checkpoint-head omissions is not supported by that counter in its JSON. Do not generalize two native dates into execution irrelevance.

Plan emphasizes sustained-move entry sources, genuinely additional evidence where available, explicit source/policy/quantity payoff labels, limited nonlinear/path models, policy-matched management and causal one-account comparisons. No global full-panel survivor gate may leak into earlier days. Shared wallet30,000/day consumed full-premium risk<=10,000; legacy/protected22 controls retained; research AUTHORIZED10 floor20,000 only in capital/integration. Permission is not a spending target.

New strategy code/scoring remains unimplemented. Missing quotes/basket/news evidence blocks the affected family; no download/export authority inferred. Preserve immutable ancestors and unrelated dirty docs. No runtime/config/migration, Production, normal F&O, E03.2 or EN55 change; nothing pushed/deployed. Atlas runtime declarations unchanged. Remaining: developer feasibility, implementation, executable freeze, staged score, independent checks/stress/restore, complete lessons and separately authorized prospective comparison.


<!-- EXPIRY_RESULTS36 -->
## November 26: EN366–EN380 scored once and verified, no successor (Dev only)

Read `docs/research/simulation/2026-11-26-expiry-en366/LESSONS36.md` first, then VERIFICATION36.md and INHERITANCE36.md. The score ran once from freeze 36b (`132cb9df`), producing 1,221 ledgers.

**Verdict.** No forecast is FORECAST_USEFUL and no row is a DEVELOPMENT_LEAD. Among NIFTY minute PRIMARY books, 146 are INCONCLUSIVE and 7 are NO_LEAD.

**Forecasts.**
- Every model's predicted top quintile loses after costs under both fill models.
- The index-move forecast equals the zero forecast.
- The old velocity forecast is worse than zero.
- V0 (EN368:0004) abstains almost always: 4 campaigns on 3 NIFTY dates, +₹1.3k, gone with a one-minute delay.

**Costs and data.**
- Fees (about ₹49 per one-lot round trip) exceed the typical 2–8-minute move.
- EN374 is blocked: V0 has no native positive action. EN372 is INSUFFICIENT_NATIVE_TRAINING.

**Management and capital.**
- The value-exit head damages B.
- The checkpoint and add heads lack support.
- Kelly and AUTHORIZED10 are leverage on the same few dates.

**Verification.**
- Reference parity: 65 books.
- Tests: 18 pass.
- The independent verifier: 351,780 of 351,780 label cells, 730,850 fee and cash events and 218,715 wallet days reconcile. Its rule triage found no engine defect (`verification36b.json`).
- 40 of 40 fresh reruns are identical.
- Stress: 4,896 files. Archive: 6,117 files restored.

**Disclosed.**
- Score attempt 1 aborted unread.
- A label-cap bug was found by the verifier before money.
- EN376's zero-remainder ordering, and the EN376–EN378 "~V0" rows using LEASE exits.

No push or deploy; Production untouched; other agents' dirty files preserved.


<!-- EXPIRY_FREEZE36B -->
## November 26: EN366–EN380 freeze 36b (attempt 1 aborted unread)

The first score from `51bf128b` crashed in the score worker on a reference-controller lookup, before any ledger was read. The failed attempt is preserved unread in `_local/failed1`.

The fix adds a regression test that runs the real worker for every case kind. Parity (65 books), 18 tests and the counts were rerun and refrozen as 36b. No rule, label, forecast or setting changed; see IMPL36 Amendment 36b.

Dev only. Nothing pushed or deployed.


<!-- EXPIRY_FREEZE36 -->
## November 26: EN366–EN380 implemented and frozen (Dev only; no money read)

The executable freeze is in `docs/research/simulation/2026-11-26-expiry-en366/freeze36.json`. Read `README.md`, `IMPL36.md` (with Amendment A) and `EVAL36.md` there.

**Scope.**
- 248 cases: the 82 proposal settings, plus contexts, named controls and 11 references.
- Labels: one-lot engine runs of 34,423 actions under 15 policies.
- Forecasts: strictly chronological (50 fit / 10 calibration dates).

**Pre-money receipts.**
- Parity: the archived references reproduce by dict equality with hooks36 installed.
- `test36.json`: 17 mechanics tests PASS.
- Phase-0 counts.
- The independent verifier's `pre` mode (written from IMPL36 only) matches:
  - features on all 34,423 rows;
  - 351,780 of 351,780 label cells;
  - 16 V0 refits;
  - chronology on 12,576 spec days.

**Count-only findings recorded before money (Amendment A).**
- V0 admits 6 NIFTY actions on 4 dates, none on SENSEX, and nothing on native days. So EN374 is BLOCKED_NO_VALIDATED_FORECAST.
- The checkpoint and add heads lack support: EN376/EN378 model cells are NOT_ADAPTED.
- The label-cap bug the verifier found is fixed, and everything was rebuilt.

**State.** No Production, runtime, configuration, push or deploy. Other agents' dirty files are preserved.


<!-- EXPIRY_PLAN36 -->
## November26:next fifteen expiry families proposed, EN366–EN380

Read the [developer handover](research/simulation/2026-11-26-expiry-en366-plan/README.md),
[family details](research/simulation/2026-11-26-expiry-en366-plan/FAMILIES36.md),
[shared contracts](research/simulation/2026-11-26-expiry-en366-plan/CONTRACT36.md)
and [verification protocol](research/simulation/2026-11-26-expiry-en366-plan/PROTOCOL36.md).
This is a proposal, not implemented strategy code or an executable score freeze.
No new returns computed. Predecessor completion52a96593 remains unchanged.

15 families/82 finite settings(12diagnostic/70monetary), before named controls,
contexts and stress. Separate underlying forecasts from option response; model
nonfill/target/stop/timeout and payoff magnitude; isolate tails and common option
repricing; test conditional exits/additions before confidence sizing. Native
fast-source feasibility is diagnostic until enough independent data exists.
Fixed references:V0 EN368:0004,tail EN369:0003,risk EN379:0004.

Wallet30,000/day risk10,000. Preserve PROTECTED22 and LEGACY controls; separately
test AUTHORIZED10 with20,000 floor only in sizing/portfolio families. No silent
risk relaxation, top-up or larger wager from an unsupported forecast.

All known histories remain exposed; native core onlyNov3/9 NIFTY. No forward or
live qualification, Production/normal F&O/E03.2/EN55/runtime/config/migration
change, download, recorder export, push or deployment. Other dirty files and
shared documentation tails preserved; atlas315 runtime modules unchanged.
Remaining:developer feasibility/count checks, implementation, executable Git
freeze, one score, independent reconstruction, all-arm stress/archive and
complete reports/inheritance. At most two later prospective hypotheses.


<!-- EXPIRY_COMPLETE35 -->
## November26: main15 plus seven after-learning expiry families complete

Read [combined report](research/simulation/2026-11-25-expiry-en359/REPORT34_35.md),
[lessons](research/simulation/2026-11-25-expiry-en359/LESSONS35.md),
[inheritance](research/simulation/2026-11-25-expiry-en359/INHERITANCE_UPDATE34_35.md)
and acceptance35. Main EN344–358:68 settings/78 contexts,724 books. Extra EN359–365:
27 settings/31 contexts plus24 diagnostics,425 books(336new/89hash-reused).
No new successor qualifies; all screens fail or are inconclusive, all histories exposed.

EC2 forecast overprediction is now measured. A2-minute hold reduces old
NIFTY ordinary loss45732.80 to25396.77 but does not make profit. Strict prior calibration
abstains. One-lot price ceilings retain a two-date DD benefit; early net-profit arming
protects an existing winner. New giveback variants mostly alias controls. Coherent
inner research clocks service shifted reviews; default1-second financial parity holds.
These are isolated replay findings, not Production bug or profit qualification claims.

Extra16 tests,38 reference books,48 fresh-process checks, all425 financial
rebuilds, independent forecast/label/all-date calibration,1848 stress arms,
2285 archived files restored. Original diagnostic adapter failure preserved;
version35b retains3 complete bridges and adds mandatory lagged metadata only.
Main acceptance unchanged; full failure/anatomy/command/archive evidence retained.

Wallet30000/day risk10000 subject to22000 protected floor, both controllers,
paid premiums/fees and sweep. Native core only Nov3/9 NIFTY; other cohorts partial.
Nothing pushed/deployed; Production, normal F&O, E03.2, EN55, runtime/config/migrations
untouched. Other dirty files/shared tails preserved; atlas315 unchanged.
Remaining: untouched prospective evidence is still needed before promotion;
no unfinished implementation or verification in this authorized research wave.


<!-- EXPIRY_CHECK35 -->
## November26:extra expiry score complete;diagnostic adapter recovery

EN359–EN365 primary score completed once from source1c30b62b:425books,
336new and89main-reference files retained by hash. No promotion or deployment.
Source/rules/settings remain frozen. Main15's acceptance remains unchanged.

The separate resolution bridge exited1 after three complete B specifications:
its aggregated native-minute Tape lacked inherited noise13/cache13 opening
metadata. Original diagnostic source/log/forecast and three complete bridge
files are preserved. diagnostics35b adds strictly lagged mandatory metadata
without altering prices,signals or strategy rules;its recovery freeze includes
adapter checks and hashes. Only unfinished bridge specifications remain.
This is a diagnostic adapter defect,not a Production or primary-score defect.

Read PLAN35 and diagnostic-recovery-freeze35. Remaining:finish diagnostic
bridge,all-file independent reconstruction/fresh runs,stress/clock wallets,
archive restore,all-cell explanations and combined inheritance. Replay stays
offline/below-normal. Other dirty files/shared tails preserved. No Production,
normalF&O,E03.2,EN55,config,migration,provider,push or deploy change;atlas315.


<!-- EXPIRY_FREEZE35 -->
## November26:seven after-learning expiry families frozen,EN359–EN365

Main15families completed and checked in34e7a472 before this wave opened. Read
[PLAN35](research/simulation/2026-11-25-expiry-en359/PLAN35.md),
[finite grid](research/simulation/2026-11-25-expiry-en359/grid35.json) and
[counts](research/simulation/2026-11-25-expiry-en359/PHASE0-35.md).
Seven families:forecast/resolution diagnosis,horizon-aligned exits,one-lot
ceiling controls,early profit arming with real giveback,strict previous-expiry
calibration,fixed S15+MG composition and coherent inner management clocks.
27strategy parameter settings/31contexts plus24diagnostic comparisons;named
controls/references kept separate. No new outcome35 summaries inspected.

16mechanics/causal/offline/restart/writer tests and38complete referencebooks pass.
Count-only activation has168profile/cohort rows:95active,73without funding.
Unknown calibration abstains;cash-only outcomes cannot qualify as active success.
Source/data/settings/labels/control/test/count/environment hashes committed
before one score. Old references reused by hash after proven reproduction.
Coherent default clocks preserve B/S15/MG bank/mark records;phase tests must
exercise inner native reviews/additions/fast overlays rather than only outer
policy service. No implicit change to main34's absolute-clock stress outcomes.

Replays are process-network-disabled,below-normal priority,one scoring worker.
No Production/normalF&O/E03.2/EN55/runtime/config/migration change. No provider
calls,downloads,exports,forward books,push or deployment. Native core remains
onlyNov3/9 NIFTY;other supplied cohorts partial,197/63old minute dates exposed.
Normalized lot/spread/bar-volume assumptions are not broker execution proof.
Other dirty files/shared tails preserved;atlas315runtime modules unchanged.

Remaining:one score,diagnostics,independent cash/marks/wallet/label/source and
fresh-process checks,all-cell stress and coherent phase wallets,full archive
restore,all-date/year/component/anatomy reports and complete combined inheritance.
No profitable successor or future-capital qualification is claimed.


<!-- EXPIRY_COMPLETE34 -->
## November25: EN344–EN358 complete;seven after-learning slots now available

Read [LESSONS34](research/simulation/2026-11-25-expiry-en344/LESSONS34.md),
[inheritance](research/simulation/2026-11-25-expiry-en344/INHERITANCE34.md),
[verification](research/simulation/2026-11-25-expiry-en344/VERIFICATION34.md) and
[acceptance](research/simulation/2026-11-25-expiry-en344/acceptance34.json).
15families/68settings/78contexts/130profiles scored once:724books,15mechanics and
3outer-polling checks,23complete referencebooks,7950pre-money and18174post-score
source maps,all-file paise/mark/wallet reconstruction,82fresh-process checks,
802primary/stress and78polling archive files restored. No development lead or
qualified successor. All original failures and exact recovery versions retained;
no primary strategy rescore. SourceAED62334;checking sourceDD6F5F79.

EC2 is active189/197old NIFTY dates but loses45732.80 independent ordinary net,
including negative26900.25gross. The same native auxiliary improves two-date
ordinary net1268.47→3907.61,but hurts old-history portfolio net/DD. MG NET0.5R
stall arming protects one winner earlier:166.28→653.72/663.45ordinary;not proof.
Every new ordinary row fails positive-net-without-besttwo-date robustness.

Two specific gaps merit the separately authorized extra learning wave. The
economic source forecasts1–4minutes but uses an8minute lease:wrong entry and
overholding have not yet been separated. Offset polling also exposes inherited
exact-second macro/15sec management guards;the outer-loop latch does not make
inner native reviews/additions/overlays phase coherent. Primary1sec results are
unchanged. These are research-engine limitations,not a Production bug finding.

Remaining in the user's request:register/implement/freeze/test seven additional
families EN359–EN365 only after this completed main gate. Keep main outcomes
unchanged and every new result exposed-development only. No profit guarantees,
new forward book or capital deployment. Full tables,date/component/anatomy and
trade cases saved;large derived ledgers local/hash-indexed,not added toGit.

Dev research only;normalF&O,shippedE03.2/EN55,Production,runtime/config/migrations
untouched. No provider/API/download/export,push or deployment. Existing dirty
files/shared tails preserved. Atlas315runtime modules unchanged.


<!-- EXPIRY_CHECK34 -->
## November25: EN344–EN358 scoring;versioned checking supplements frozen

Primary source freeze remains aed62334,15families/68settings/78primarycontexts.
The one primary score is running without rule changes or new financial totals
being inspected. Extra5–7slots remain CLOSED until the main results/checks finish.

Read [checker notes](research/simulation/2026-11-25-expiry-en344/CHECKER_NOTES34.md).
Retained frozen component renderers show realized position net;the additive34b
table separately reconciles still-open premium debit. Summary/ledger strategies
are unchanged. EN351 single-model controls retain a one-lot disagreement sizing
confound and must not be called pure model comparisons. The RANDOM_SIDE diagnostic
prediction uses2minutes even when the source horizon is1;the original verifier
will be run first and any checker-only correction separately versioned.

The original unrun polling-stress prototype could starve management under offset
clock lattices. Version34b latches due reads to the next observed sample. Three
known-reference checks now pass,including resume from a real funded state. Two
initial nonstarvation tests had wrongly required a phase-refused entry to fill;
their failures are retained. No polling return scores inspected. Its exact source
and receipt are bound before stress scoring. This changes research checking only,
not primary rules or live scheduler/execution. Reporting/input-funnel supplements
do not rescore or tune the primary strategy.

Remaining:finish one score,independent reconstruction including the original
checker attempt,all-cell stress/polling/archive restore,complete attribution/
year/date/report/inheritance;then open justified learning slots separately.
Dev research only;Production,normalF&O,E03.2/EN55,runtime/config/migrations and
provider allowance unchanged. No API/download/export/push/deploy. Other dirty
files/tails preserved;atlas315runtime modules unchanged. No qualified successor.


<!-- EXPIRY_FREEZE34 -->
## November 25: EN344–EN358 executable research freeze

Read [PLAN34](research/simulation/2026-11-25-expiry-en344/PLAN34.md),
[implementation](research/simulation/2026-11-25-expiry-en344/IMPL34.md) and
[original finite protocol](research/simulation/2026-11-25-expiry-en344-plan/PROTOCOL34.md).
Fifteen families,68 parameter settings/78 primary contexts plus fixed controls.
New causal entries,immutable selected-contract limits,profit arming/stalls,loss
thesis,reload and reserved shared books implemented in isolated research modules.
Inherited engines remain immutable. Fifteen mechanics tests,23 complete reference
books and independent7950 source maps/30869 cues pass before new money is read.
Final count receipt binds executable sources;all source/data/settings hashes are
committed before the single primary score. Pre-score stopped count attempts and
test-reference corrections are disclosed;no financial strategy result used.

Only197/63 exposed NIFTY/SENSEX minute dates and supplied native evidence are used.
Native NIFTY core onlyNov3/9;Oct27 and both SENSEX dates stay separate partial
cohorts. Missing depth,receipt clocks and verified dated masters remain unavailable.
Normalized lots/spread/volume are conditional bar proxies,not confirmed fills.
Native-only seconds outcomes are never invented on older years. Both relevant
cash controllers,ordinary/adverse/catastrophe,delays,source reconstruction,all-cell
stress,polling phases,archive restoration,attribution and full inheritance remain
required before completion. Additional polling/reporting helpers are bound in the
same source commit;they do not change primary strategy arms.

Extra5–7 learning slots remain CLOSED until this primary score and its checks
have completed and lessons are read. No successor/profitability claim or forward
registration. Dev research only;normalF&O,E03.2/EN55,runtime and Production untouched.
No new download/export/API/push/deployment,migrations or configuration changes.
Other dirty files/tails preserved;atlas315runtime modules unchanged. Remaining:
single score,verification/stress/report,then separately freeze justified extras.


<!-- EXPIRY_PLAN34 -->
## November 25: next fifteen expiry families planned, EN344–EN358

Read [PLAN34](research/simulation/2026-11-25-expiry-en344-plan/PLAN.md),
[FAMILIES34](research/simulation/2026-11-25-expiry-en344-plan/FAMILIES34.md),
[CONTRACT34](research/simulation/2026-11-25-expiry-en344-plan/CONTRACT34.md) and
[PROTOCOL34](research/simulation/2026-11-25-expiry-en344-plan/PROTOCOL34.md).
Fifteen families,68 finite primary parameter settings plus named controls. New
economic/early/renewed/repair/expansion/premium-state entries are separated from
winner protection,loss-thesis checks,execution and fixed reserved-budget mixes.
Up to44 settings have conditional minute support;24 are native-only. No old-year
seconds invented. Every unsupported/alias/inert case must remain explicit.

Important qualification:MG improved ordinary two-date net and marked drawdown,
but adverse net fell78.25→52.64. S15 improved onlyone funded campaign. Neither
is a proven successor. The plan keeps ordinary/adverse,new losers/missed winners,
both cash controllers,source activation and partial-data limits visible.

Planning validation checks grid/counts/fixed component IDs and prior report/
receipt bindings only. No new strategy code,score or forward nomination. Next:
fresh implementation folder,complete parity/input/count-only tests,commit full
executable/data/settings freeze before money,then one score,reconstruction,
stress/archive restore and complete component/date/year/anatomy/inheritance.

Only Dev planning files changed;normalF&O,shippedE03.2/EN55,runtime,Production,
settings/migrations,provider quotas untouched. No downloads,exports,push or
deployment. Existing dirty files/shared tails preserved. Atlas315runtime modules
unchanged. No daily-profit guarantee or automatic use of the10000 risk ceiling.


<!-- EXPIRY_COMPLETE32_33 -->
## November25 expiry EN329–EN343 implementation complete

Read [REPORT32_33](research/simulation/2026-11-25-expiry-en339/REPORT32_33.md),
[inheritance](research/simulation/2026-11-25-expiry-en339/INHERITANCE_UPDATE32_33.md),
[LESSONS32](research/simulation/2026-11-25-expiry-en329/LESSONS32.md) and
[LESSONS33](research/simulation/2026-11-25-expiry-en339/LESSONS33.md).
All10mainfamilies/62cells and5post-learningfamilies/19cells implemented,frozen,
scored once.507score files independently reconcile,60fresh-process reruns match,
23scoped tests pass,81-cell stress and588archive-file restore/hash checks pass.
Source freezes65fafcdd andffcb5412. No qualified successor or forward registration.

Native stall-only15sec exit explains Nov9ordinary1268.47→2309.72 at same buys/add.
Micro30 actual-contract cost gate changes two-date ordinary−1101.67→166.28 and
DD2317.19→626.85. Tiny conditional native samples,not all-year proof. New full-year
minute economics/additions/size do not beat matched B;ordinary tails/2025/SENSEX
remain problems. Native NIFTY onlyNov3/9;Oct27/SENSEX partial. No invented old-year
seconds,nativeP21 or dated broker execution. Stops not guaranteed;no-exit stress kept.

Report33's isolated diagnostic entry-stage failure retained;33b reporting-only
fix passes without strategy rescore. All component/date/year/anatomy/fee/zero/
controller/failure files and comprehensive inheritance saved. Raw archives local,
tracked hashes bind them. Acceptance32_33 certifies research completion only.

Remaining for this request:none. Future strategy proof/data acquisition/forward
books are separate work. All code only Dev research;normalF&O,E03.2/EN55,Production,
runtime,settings/migrations untouched. No API calls,new exports,push or deployment.
Other agents' dirty files/tails preserved;atlas315runtime modules unchanged.


<!-- EXPIRY_RESULTS32_FREEZE33 -->
## November25 expiry: ten families scored and checked;five learning families frozen

Read [LESSONS32](research/simulation/2026-11-25-expiry-en329/LESSONS32.md),
[VERIFICATION32](research/simulation/2026-11-25-expiry-en329/VERIFICATION32.md) and
[PLAN33](research/simulation/2026-11-25-expiry-en339/PLAN33.md).
Main62settings/385files scored once;15tests,14complete archived references,
60independent event maps/178fits,all finance/marks/wallet checks and40fresh reruns
pass. Full62-cell stress and447archive-file restore pass. No successor qualifies.
Native fast-profit check improves one Nov9campaign;no all-year claim. Longer fits
and changed additions do not beat the old matched references. Native NIFTY is
onlytwo request-complete conditional sessions;SENSEX/Oct27partial kept separate.

Five additional slots are opened only after reading32.19finite cells isolate
memory/decay,profit exits,latency/common fills,micro-entry economics and initial
size/addition capital. Eight tests and final count-only run pass;source/settings/
data frozen before first33score. Next:one33score,independent all-file rebuild,
fresh reruns,all-cell stress/archive restore,component/date/year/anatomy reports,
inheritance and final acceptance. The main32 reporting helper's zero-count
formatting failure is preserved/corrected without rescoring any strategy.

All work Dev research only;no normalF&O,shippedE03.2/EN55,Production,configuration,
migration,provider calls,new exports,push or deployment changes. Old history
exposed,new ZIP dates previously studied. Tests do not qualify profit. Shared
dirty tails and other agents' work preserved. Atlas315runtime modules unchanged.


<!-- EXPIRY_FREEZE32 -->
## November25 EN329–EN338 executable research freeze

Read [PLAN32](research/simulation/2026-11-25-expiry-en329/PLAN32.md) and
[IMPL32](research/simulation/2026-11-25-expiry-en329/IMPL32.md). Implements all62
primary settings and named matched controls beside immutable round31.15 mechanics
tests pass,14 archived complete reference books match,60 independent new-source
event maps match on all five supplied days. Count-only activation completed on
the final source;no new profit totals inspected. EN332/337 emit plans but no
adverse-model fills in the small native cohort;no threshold was loosened.

Five counted inert engine edits;elapsed windows and buy/sell clocks explicit.
Economic/addition families have the full old minute cohort;seconds-only families
have the supplied five sessions. Complete-request NIFTYNov3/9 is separate from
partialOct27. SENSEX/BOTH native rows remain partial proxies. Normalized65/20 lots
and bar-volume participation are conditional research assumptions,not broker
fills or dated-master verification. Native P21 is not adapted;its full archived
minute control reproduces. No fabricated older-year seconds or merged archives.

Next:one score,all-file finance/marks/wallet/source reconstruction,full registered
primary stress,archive restore and complete component/date/year/anatomy reports.
Only after reading the completed score may the five extra slots open under a
separate learning plan/freeze. No Production/runtime,normalF&O,E03.2/EN55,
configuration/migration,API requests,new exports,push or deployment changes.
Other agents' dirty files/tails preserved;all research data stays in ignored local
storage. Atlas regenerated;315 runtime modules,unchanged. No qualification claim.


<!-- EXPIRY_PLAN32 -->
## November 25: next ten expiry families planned; supplied seconds archive audited

Read [FAMILIES32](research/simulation/2026-11-25-expiry-en329-plan/FAMILIES32.md),
[PROTOCOL32](research/simulation/2026-11-25-expiry-en329-plan/PROTOCOL32.md),
[DATA32](research/simulation/2026-11-25-expiry-en329-plan/DATA32.md) and
[INHERITANCE32](research/simulation/2026-11-25-expiry-en329-plan/INHERITANCE32.md).
EN329–EN338:10 finite families/62 primary cells,including declared aliases,plus
controls. Covers execution parity,short no-chase confirmation,new fast entry
clocks,failed excursions,curvature economics,joint loss damage,profitable exit
cadence,marginal paid adds,earlier hours and fixed reserved-budget composition.

Owner-supplied full-seconds-20261125.zip is read only;17 members/CRC/checksums,
manifest digest,SQLite integrity,3806684 OHLC rows and220 instrument gap masks
pass. Three audit tests pass. Five sessions;three request-complete,none raw-grid
complete. SENSEX futures age≤2sec coverage only5.7%/15.8% in the pre-exit window;
fast full-day claims unavailable there. No price patterns,returns or P&L read.

This is a plan/data audit,NOT a new executable freeze or strategy score. Next:
implement in a fresh Dev folder,parity/counts/tests first,commit executable freeze,
score once,all-file reconstruction/stress/restore and complete year/trade anatomy.
All previously examined dates stay exposed;new artifact is not automatically a
holdout. B=EN319:0007 remains only a same-size historical management lead. No
qualified successor or guarantee of profitable expiries. No Production/runtime,
normal F&O/E03.2/EN55,configuration/migration,API requests,new exports,push or
deployment changes. Other agents' dirty files/tails remain preserved.


<!-- EXPIRY_COMPLETE31 -->
## November 25: EN314â€“EN328 implementation and verification complete

Read [LESSONS31](research/simulation/2026-11-25-expiry-en324/LESSONS31.md),
[VERIFICATION31](research/simulation/2026-11-25-expiry-en324/VERIFICATION31.md),
[INHERITANCE_UPDATE31](research/simulation/2026-11-25-expiry-en324/INHERITANCE_UPDATE31.md)
and round30 lessons. All ten main families/66 primary cells plus five separately frozen
learning families/38 cells are complete. Round30:416 score ledgers, full independent
financial/source rebuild,36 fresh reruns,804 stress arms,137 restarts,478 file restores.
Round31:112 ledgers, all-file financial rebuild,16 fresh reruns, all32 minute primary
cells stressed,147 file restores and802 raw export chunks rehashed. Exact counts,
commands, failures and archive-only recoveries are retained. All106 original minute
files were reused byte-identically through31b/31c;no selection or financial rescore.

The useful same-size NIFTY lead is EN319:0007=EN327:0006, combining Stall4/Hold2u0
with C+A protected:continuous ordinary36885;2026 ordinary9421 versus3962 priorC+A,
same ordinary markedDD4890. OnlyTWO improved exits;ordinary withoutbest2 remains
negative,2025 loses and SENSEX loses. EN327:0009's5000 initial cap increases2026
ordinary to18852 withDD10827:capital trade-off, not better entry prediction. New
active entry sources still lack robust economics. All6 one-day quote variants lose.
No candidate qualifies, no forward registration or live risk change is made.

All authorized development/testing/report work is complete. Remaining limits are
fresh qualification, broader received-depth evidence and dated master availability.
No Production/runtime/normalF&O/E03.2/EN55, configuration/migration, download/export,
push or deployment changes. Whole application suite not run;research checks passed.
Other agents' dirty files/tails remain preserved. Research archives stay local;
Git alone is not a complete evidence transfer. Atlas regenerated:315 modules, unchanged.


<!-- EXPIRY_AMEND31C -->
## November25 round31 actual-worker archive correction

The31b retry exposed a quote-writer module alias error.No quote ledger was written and no
follow-up profit total inspected. All106 minute files remain byte-identical in both folders.
31c fixes only worker namespace/version routing;strategy,settings,data and engine are unchanged.
The real-packet regression now calls the ACTUAL worker and writer,then independently rebuilds
its stored cash,depth and marks. Original freezes,logs and started receipts remain.
Next:complete six quote archives,reuse106 original minute ledgers,then all-file verification,
stress,restore and reports.No Production/runtime/normal F&O/config/migration,acquisition/export,
push or deployment changes. Read IMPL31 and freeze31c for the exact recovery provenance.


<!-- EXPIRY_AMEND31B -->
## November25 round31 serialization amendment and complete minute reuse

First follow-up score stopped on Rule11 JSON serialization in quote output.No follow-up profit
totals were inspected.106 complete minute files generated under306ddc38 are preserved,all
hashed and retained;no selective reuse or financial recomputation.Originalfreeze31 and failed
started/log/source commit remain.Newfreeze31b changes only archive conversion and recovery;
all effective strategy settings and inputs are identical. Existing P18.trim converts quote rule
objects while preserving cash/packet fields.A real quote archive roundtrip independently
rebuilds4 fee events,4 packet fills and966 marks. New ledger folder keeps originals untouched.
Next:commit amendment,successfully archive six quote cells,reuse106 byte-identical minute
ledgers,then independent verification/stress/report. No new financial results read,no strategy
promotion,Production/runtime/normal F&O/config/migration,acquisition/export,push or deployment.


<!-- EXPIRY_FREEZE31 -->
## November25 EN324–EN328 separately frozen learning families

Read[PLAN31](research/simulation/2026-11-25-expiry-en324/PLAN31.md) and IMPL31 in that folder.
Five families38 primary cells:6 one-day received-depth executions,9 combined-exit stability,
8 DC economic-gate/exit,9 paid-exposure,6 selected-contract. Source/effective settings/parent
bindings and count-only activation fixed before new money.9 minute mechanics,5 packet-policy,
5 real-packet lifecycle tests pass;current-source quote cash/depth/marks independently rebuilt.
engine31 is seven counted inert hooks over round30;all-off and combined-exit center reproduce.
Six EN316 random-side control corrections receive new FIX31 identities,primaries unchanged.
Next:one score,independent all-ledger and packet rebuild,all-primary stress/archive,full reports.
No new results read.Quote evidence one exported NIFTY expiry only;all data exposed,no
qualification or broker-fill claim.No Production/runtime/normal F&O/config/migration,
acquisition/export,push or deployment changes.Other agents dirty tails preserved.


<!-- EXPIRY_RESULT30 -->
## November25 EN314–EN323 score and independent checks complete

Read[LESSONS30](research/simulation/2026-11-25-expiry-en314/LESSONS30.md),COMPONENTS30,RESULTS30,YEAR30,
ANATOMY30 and VERIFICATION30 in that folder. Source freeze271a0932:66 primary cells,416 ledgers,
18 tests,24 archived references,383426 fee events,2018455 marks,1238 wallet paths and36 fresh
reruns. Independent full new-source event audit,all-primary stress804 arms,137 restarts and478
file restores pass. Stress finalizer dependency failure retained/recovered without rescore.
EN319:0007 C+A/FIRST_TRUE improves NIFTY continuous adverse41108/ordinary36885;2026 10759/9421
versus prior C+A5368/3962,same DD2583/4890. Only TWO changed exits;ordinary w/o best2 remains
negative and2025 loses. No qualification. Active new sources mostly lose. Protected concurrency
funds the old overlap,but2026 remains negative. Dated master unavailable;quote lifecycle follows
separately. EN316 random-side post-veto defect quarantined,new FIX31 controls planned.
Five learning families EN324–EN328/38 cells:quote execution,exit stability,DC economics,paid
exposure,selected-contract cost. In implementation/counts,not yet financially scored. Read PLAN31.
Dev only;no runtime/config/migration,normal F&O,Production,acquisition/export,push or deployment.
Other agents dirty documentation tails preserved;postcommit consistency check required.


<!-- EXPIRY_FREEZE30 -->
## November25 EN314–EN323 executable research freeze

Dev implementation uses immutable round29 ancestry,66 declared primary cells and named controls.
Read [PLAN30](research/simulation/2026-11-25-expiry-en314/PLAN30.md) and
[IMPL30](research/simulation/2026-11-25-expiry-en314/IMPL30.md).18 mechanics tests and24 complete
archived reference ledgers pass;all66 activation rows and action aliases recorded without new
financial totals.58 primary minute cells supported;EN318 quote order/coverage implemented but
full received-packet LEASE adapter is an explicit remaining engineering boundary;EN321 dated
master scope unavailable. Four received EN314 references exist on exported Nov17.
Source/effective-settings/input ancestry frozen before score.No new score read yet.
Next:score once,independent ledger/wallet/source checks,all-primary stress/archive/anatomy/lessons;
then five separately frozen learning families,including remaining execution work if supported.
No Production/runtime/normal F&O/config/migration,acquisition/export,push or deployment changes.
Other agents dirty tails preserved;postcommit documentation check required.


<!-- EXPIRY_SUCCESSOR30 -->
<!-- Fragment hosted by documents under docs/; links resolve there. -->
## November 25 expiry research successor inheritance and next ten families

Start the new agent at [successor README](research/simulation/2026-11-25-expiry-successor/README.md),
then [inheritance](research/simulation/2026-11-25-expiry-successor/INHERITANCE.md),
[history](research/simulation/2026-11-25-expiry-successor/HISTORY.md),
[development recipe](research/simulation/2026-11-25-expiry-successor/DEVELOPMENT.md) and
[EN314–EN323 proposal](research/simulation/2026-11-25-expiry-successor/FAMILIES30.md).

Targeted round29 review:21 mechanics checks pass again,345 ledger hashes match,nine selected
ledgers/8,833 daily records/2,152 cash events reconcile. This is not a new full financial or
predicate rerun. [Review qualifications](research/simulation/2026-11-25-expiry-successor/REVIEW29.md):
5k-quota portfolio halt is Mar7 adverse/Feb22 ordinary;L's20 campaigns span18 adverse dates;
SENSEX ordinary and one-date small-cap controls are exceptions to blanket loss language.
Pre-freeze preview count also needs clarification (twelve stated,thirteen IDs listed).

Ten proposed families/66 primary cells:four new causal entry clocks;received-quote execution;
fixed winner-exit interaction;matched controller/concurrency/quota;dated-lot feasibility;
protected auxiliary sources;fixed continuation/reversal composition. Not implemented or scored.
All history exposed;no qualified successor or prospective claim. The implementation plan,
source/data freeze,all-arm tests,independent rebuild/stress and future qualification remain open.
Handover/proposal helpers only in Dev;no runtime/config/migration,Production,normal F&O,
acquisition/export,push or deployment change. Other agents' working tails preserved.


<!-- EXPIRY_COMPLETE29 -->
<!-- Included in guides under docs/; links use that hosting directory. -->
## November 25 — EN299–EN313 implemented, scored once and verified (round 29), Dev only

Read [LESSONS29](research/simulation/2026-11-25-expiry-en299/LESSONS29.md), then [IMPL29](research/simulation/2026-11-25-expiry-en299/IMPL29.md) and [VERIFICATION29](research/simulation/2026-11-25-expiry-en299/VERIFICATION29.md).

- **Engine and scope.** engine29 = engine27 plus inert hooks29 (17 counted edits). 95 primary cells, controls and 15 archived references; 345 ledgers from freeze 29b `ffb598a5`. The first score attempt aborted on an EN300 pick bug before any ledger was read, and is disclosed.
- **Checks.** Parity 62/62 (36 archived ledgers byte-exact); 21 tests. Verification: 153,543 fee events, 621,934 marks, 137,193 rule checks, 1,002 wallet paths, 35 fresh reruns. Stress: 472 rows and 434 restarts; the archive restored.
- **Result.** No successor. The best NIFTY rows add ₹1–2k to L on 2–8 changed campaigns: EN313:0008 cost gate + 0.5R add under the protected floor; EN305:0001 hold-value exit; EN304:0004 bank after a stall. None is past the bootstrap bound.
- **Key capital finding.** Under the legacy ₹4k brake, the C+A rows halt on 2 Mar 2026 in ordinary continuity and the P21+L portfolio halts on 22 Feb 2024. Under the PROTECTED floor C+A keeps its 2026 gain (+5,368 / +3,962 vs L +4,352 / +1,994).
- **Other families.**
  - EN299's +33.6k is one trade on an already-halted account.
  - Inert: EN303 (cushion), EN310 (satellite) and EN300.
  - Negative: EN306, EN308 and EN311.
  - EN307 is no better than random; α < 1 never helps.
- **Next.** Entries remain the ceiling (35 of 43 NIFTY 2026 expiries have no L trade). Use the protected controller in any sizing comparison.
- **Status.** Nothing pushed, deployed or promoted. Production, E03.2, P21, L and normal F&O are unchanged.


<!-- EXPIRY_PROPOSAL29 -->
<!-- Included in guides under docs/; links use that hosting directory. -->
Expiry EN299–EN313 proposal, 2026-11-24: fifteen families /95 declared primary variations,
not implemented/scored. [Specification](research/simulation/2026-11-24-expiry-en299-proposal/FAMILIES29.md),
[forensic findings](research/simulation/2026-11-24-expiry-en299-proposal/FINDINGS29.md),
[protocol](research/simulation/2026-11-24-expiry-en299-proposal/PROTOCOL29.md).
Read-only re-summation: L ordinary2026 +1,994.49, adverse +4,351.91; five adverse campaigns
include +5,500.72 winners and -1,148.81 losers. Merely deleting those losses cannot yield30,000.
New qualification disclosure: EN298:0005 ordinary fresh-session2026 +3,111.32 but continuous
-1,543.18,35 zero-budget sessions after March2 halt; previous LESSONS28 continuity equality
describes adverse headline rows only. Frozen outputs remain unchanged.
Next work: implement isolated Dev hooks with archived parity, pre-money activation, executable
freeze, stress and independent wallet/ledger reconstruction. Prioritize cost+paid-add/quantity
accounting and capital continuity; true concurrent portfolio lifecycle is a separate foundation.
Validation PASS; atlas315 unchanged. Docs/read-only helpers only; no runtime/config/migration
changes, new data, push or deployment. Production, E03.2, P21, L and normal F&O untouched.
Other agents' dirty working tails preserved by prefix-only staging and postcommit checks.


<!-- EXPIRY_COMPLETE27_28 -->
## November 24 — EN279–EN298 research completed and verified, Dev only

Read docs/research/simulation/2026-11-24-expiry-en294/LESSONS28.md and VERIFICATION27_28.md,
plus RESULTS28/ANATOMY28/COMPONENTS28/YEAR28/OPPORTUNITY28. Main round27:15 families99 cells;
follow-up round28:five families28 cells. Financial scopes supported for103 primary cells;24
quote-dependent cells lack eligible evidence and receive no invented P&L. All625 financial
ledgers rebuilt/restored;304,919 fee events,1,419,739 marks,34 tests,25 reference comparisons,
16 fresh-process daily reruns. Independent audit covers1,250 wallet paths /160,238 days.

Small development improvements: cost gate35,074 vs L34,454 (higher DD2,583 vs2,443); paid one-lot
add at0.5R35,886 /2026 +5,368 with same historical DD, but worse minute-delay sensitivity.
No qualified successor. Independent larger-size returns are capital trade-offs, not account
returns. Preserving strict detector memory matters: h2 replaced49/79 strict events. Daily owned
slots do not add concurrency: the engine still holds one campaign globally. All history exposed.

EN292 EARLY/LEASE mismatch corrected by full LEASE_V2 replay of every affected cell/control and
proper reference, originals retained. Verifier-only loader/trim fixes and quote-only IOC evidence
boundary correction are versioned, no financial ledgers rewritten. Freeze commits c35a893d and
b12f92a5; completion27-28.json binds final artifacts. Source/hash/UTF-8/link/AST checks pass.
Current authorized research implementation complete. Remaining for qualification: executable
quote evidence and genuinely prospective expiry comparison; no searched-null significance claimed.
No runtime/config/migration, acquisition/export, normal F&O or Production change, push, promotion
or deployment. Other agents uncommitted working tails are preserved.


<!-- EXPIRY_FREEZE28 -->
## November 24 — Round27 scored/verified; EN294–EN298 and EN292 LEASE correction frozen

Round27:488 ledgers,245,219 fee events,1,173,071 marks and543,231 day reconstructions verify;
25 mechanics tests, eight archived reference comparisons, ten fresh-process daily reruns and
all488 physical restores pass. Read en279/LESSONS27.md. EN287:0004 is a small net improvement
with higher drawdown; no qualified successor. EN292 old money uses EARLY, so its proposed L/LEASE
interpretation is quarantined; every affected cell/control and correct reference are rerun as
LEASE_V2 in the next round. Two verifier-only namespace/trim-view corrections are versioned.

Five extra families EN294–EN298:28 cells plus controls; all12 EN292 corrections. Source,9 tests,
17 complete reference comparisons and count-only activation are frozen before a new score.
See docs/research/simulation/2026-11-24-expiry-en294/PLAN28.md. Next:one score, independent
verification/stress/archive, complete anatomy/lessons and final report. All dates exposed.
Dev only; no runtime/config/migration, provider/export, normal F&O, Production, push or deployment
change. Existing dirty tails from other agents are preserved.


<!-- EXPIRY_FREEZE27 -->
## November 24 — EN279–EN293 executable freeze (round 27), Dev only

Implemented 99 proposed cells plus named controls (253 registered configurations).
Sources and input ancestry, 25 passing mechanics/prefix/restart tests, eight exact archived
reference comparisons and final pre-money activation counts are frozen. Quote-only families
carry explicit financial UNAVAILABLE scope; 27 parameterized synthetic quote-policy checks pass.
See docs/research/simulation/2026-11-24-expiry-en279/PLAN27.md and IMPLEMENTATION27.md.
Engine/source isolated; normal F&O, expiry runtime and Production unchanged. No new financial
score read yet; next: one score, independent reconstruction/stress, anatomy and lessons, then
five owner-authorized learning families in a separately frozen round 28. No migration/config
change, provider calls, push or deployment. Other agents working tails remain preserved.


<!-- EN279_EN293_PROPOSAL_COMPLETE -->
## 2026-11-24 — EN279–EN293 next-family proposal and rounds 25/26 review (Dev only)

Read `docs/research/simulation/2026-11-24-expiry-en279-proposal/README.md`, REVIEW27.md and
FAMILIES_EN279_EN293.md. Fifteen families / 99 parameter cells are proposed, not implemented
or scored. Existing EN275:0005 remains unchanged. Both prior freezes / all 2,449 ledger hashes
verify; 29+11 unchanged mechanics tests pass; 3,238 cash events reconcile; six selected complete
daily EN275 reruns reproduce exactly. New attribution: cap-dependent admission and lot sizing
both matter (Sep1 2026 uses two lots versus one). Adverse/ordinary improvements differ; best-two
expiry removal is negative. Prior chronological selection is retrospective development evidence.
Focus: executable no-chase acquisition, earlier/rearmed entries, cost/response evidence, independent
exit attribution and explicit shared-wallet/risk ownership. Start EN279 then EN280/286. No new
financial result, candidate nomination, runtime/config/migration change, acquisition, export, push
or deployment. Normal F&O, expiry main and Production untouched. Remaining: isolated source
implementation, activation audit, executable freeze, matched scoring and prospective evidence.

<!-- EN261_278_COMPLETE_BEGIN -->
## November 24 — EN261–EN278 complete (auditor's round 25 + owner's five slots, round 26), Dev only

Read:
- `docs/research/simulation/2026-11-24-expiry-en261/LESSONS25.md` and `VERIFICATION25.md`;
- `docs/research/simulation/2026-11-24-expiry-en274/LESSONS26.md` and `VERIFICATION26.md`.

**Round 25 (EN261–EN273, the auditor's design).**
- Frozen at `5adecbf4`, scored once (`a7669595`). 388 configurations, 2,155 ledgers.
- engine25 = engine24 plus inert hooks.
- Checks:
  - parity 103/103 exact against archived round-24 records and identity cells;
  - 29 tests, including no-lookahead on real native and minute tapes;
  - every ledger rebuilt, with 182,517 rule rechecks and fresh reruns identical (`verify25b.py` corrects two verifier bugs; no result changed).
- **Findings:**
  - the no-chase entry limit (EN266) is the one real lesson: trend lease stream TL60 NIFTY +29,286 vs +18,427 (family p = 0.0015), but it hurts the P21 parent;
  - B (round 24's native stream) loses 65,358 on 197 NIFTY minute expiries;
  - lock anchor, soft warning, lease evidence, cash floors, premium exits and one add are inert or harmful;
  - EN270 INELIGIBLE;
  - EN261 on 17 Nov: real depth changed which trades happen (candle +245 vs depth −537).

**Round 26 (EN274–EN278, the owner's five slots, designed from round 25).**
- Frozen at `b98f3642`, scored once. 55 configurations, 294 ledgers.
- Parity 26/26 exact; 11 tests; verification PASS (`verify26b.py` corrects one verifier bug).
- **Finding: EN275, a no-chase (1% cap) trend lease stream on NIFTY.**
  - Gate 0.55: +34,872; gate 0.60: +34,454 (vs +17–18k at an 8% chase).
  - Drawdown 2,443; 2026 +3.9k / +4.4k.
  - Walk-forward picks 1% every year, out-of-sample positive 2024–2026; positive both before and after 20 Nov 2024.
- **Its limits:**
  - under ordinary fills the gain is about half (+7–8k);
  - only 18–23 trades; about flat without its best two days;
  - fails on SENSEX;
  - every book turns negative with a one-minute entry delay.
- **The other slots:**
  - inside the P21 account the stream still displaces parent winners (EN274 not significant);
  - retrying refused chases is worse (EN276);
  - capping add chase hurts (EN277);
  - scaling the parent to ₹5,000 under PROTECTED22 with the stream capped at ₹2,500 (EN278) gives a wallet of ₹1,18,425 at drawdown ₹7,326: a capital trade-off.

**State.**
- No Production, runtime, normal F&O, capital or config change. Nothing deployed.
- Committed locally, not pushed (the owner's call).
- Ledgers stay in `_local`, hash-indexed.

**Owner decisions.**
1. Forward paper test of EN275:0005 (gate 0.60, 1% cap, NIFTY) as its own book next to P21.
2. Real-quote check of its limit orders (recorder exports need the owner's OK).
3. A separate capital decision on EN278-style scaling (drawdown about 7k).
<!-- EN261_278_COMPLETE_END -->

<!-- EN261_EN273_PROPOSAL_COMPLETE -->
## 2026-11-24 next expiry research proposal (Dev only)

Reviewed round24 source,75 completion-bound artifacts,three existing trade cash/fee sums and raw
signal inputs;prior executable/input freeze still verifies. New proposal:EN261-EN270 ten families
(77 cells),conditional EN271-EN273(16 cells),EN274/275 reserved. See
`docs/research/simulation/2026-11-24-expiry-en261-proposal/FAMILIES_EN261_EN273.md` and REVIEW25.md.
Focus:executable triggers,entry-dependent locks,soft-warning versus hard safety,thesis damage,
lease progress,entry cost,common master events/information quality,bounded order retry and strict
portfolio integration. Proposal validation passes. No new executable strategies or financial
scores;all supplied native dates remain exposed development. Implementation and executable freeze
are the next phase. Normal F&O/expiry runtime and Production unchanged;no acquisition,export,push
or deployment. Documentation-only,no migration/configuration impact;other working edits preserved.

<!-- EN246_EN260_RESULTS_COMPLETE -->
## 2026-11-24 EN246-EN260 completed offline study (Dev only)

Implemented100 primary variations plus366 controls/references. Scored92 candle-supported cells
in14 families;EN259's8 queue-sensitive cells remain bounded quote diagnostics. No frozen nominee
or native qualification. Recent EN251:0002:1750.36 across Nov17/19/23 versus parent928.22;one SENSEX
near-doubling contributes2016.09 and a5s added entry delay cuts that win to85.60. EN246 directional
state improves its old matched trend book by1557.70,but2026 still loses and wallet retention fails.
See docs/research/simulation/2026-11-24-expiry-en246/LESSONS24.md and ANATOMY24.md.

Checks:47 mechanics/prefix tests;21 archived full-record parities;2742 independently reconstructed
ledgers,1288922 fee events,10290619 marks;44 identical fresh-process reruns. Main1786 stress/94
restart cases plus registered38 followup stresses/6 pending-open-pending-exit roundtrips pass.
Independent integer audit:5484 wallets/282612 days. All2742 archive members physically restored
and rehashed. Corrected quote diagnostic:36 rebuilt walks;invalid first attempt preserved.
No full application suite rerun:application source/configuration unchanged. Source freeze b15c43f0;
versioned diagnostic052ac60b;targeted registration0877322b. Final identity in Git/delivery and local
postcommit receipt. Atlas regenerated(315 modules);other working edits preserved.

Supported implementation/reporting complete;STATUS24.md supersedes the frozen plan's historical
remaining text. Scientific gaps:tiny/exposed native support,passive queues/acknowledgements,dated
execution fidelity and unregistered combined control paths. New data/forward registration and any
runtime promotion remain separate decisions. No Production/normal F&O/runtime change,provider or
broker calls,new Production export,push or deployment. Local archives stay ignored;do not publish
other agents' unpublished branch work accidentally.

<!-- EN251_TARGETED_STRESS_FREEZE -->
## 2026-11-24 targeted native-sample falsification freeze (Dev only)

The100-cell/466-configuration round24 score completed successfully;general verification and
1786-case stress/restart checks are running. An independent integer audit passes5484 wallets
and282612 wallet-days. Its first all-sale-fees assertion was corrected to the actual proceeds-funded
variable-fee contract;original attempt retained and no financial model/result changed.
EN251:0002 is a descriptive3-session maximum,not the preselected central test or a nominee.
Before supplementary outcomes,a fixed38-case falsification panel and6 pending/open/pending-exit
restart checks are registered for Nov19/23. It can reject that apparent lead,not qualify it.
See FOLLOWUP_STRESS24.md and WALLET_AUDIT_NOTES24.md. Remaining: finish verification,registered
followup,physical archive restore,component/anatomy/lessons and results commit. No Production,
normal F&O,runtime,provider,push or deployment change.

<!-- EN259_DEPTH_CORRECTION_FREEZE -->
## 2026-11-24 corrected quote-diagnostic freeze (Dev only)

The first depth diagnostic is preserved but INVALID: the immediate arm incorrectly required an
exact-time packet,while delayed arms reused the wrong arrival lower bound. No strategy P&L was
computed. The versioned depth24b correction uses each order's own arrival and the first fresh
packet within2s;4 mechanics tests pass. New source/data freeze precedes the corrected run.
Original source,freeze and results retained;see DEPTH_ERRATA24.md. Main round24 strategy source
and scoring are unaffected. Remaining: corrected diagnostic,main score,stress,independent ledger
rebuild and final Anatomy/Lessons. No runtime/Production,provider,broker,push or deployment.

<!-- EN259_DEPTH_SUPPLEMENT_FREEZE -->
## 2026-11-24 existing Nov17 depth diagnostic freeze (Dev only)

The existing exported Nov17 recorder evidence now overlaps the supplied option chain. Frozen
supplement: central EN247 signal intents at1/5/10/30s, original picker/8% limit, whole-lot5-level
marketable walk, immediate versus delayed no-passive replacements.4 mechanics tests pass;
all802 original export chunks match manifests and the earlier independently audited export.
This is intention-level execution evidence, not strategy/portfolio P&L or confirmation of passive
fills/cancel acknowledgement. Full EN259 queue-sensitive comparison remains unavailable.
Main round24 source is unchanged, its score is running. Remaining: run frozen depth diagnostic,
rebuild accepted walks, finish main score/stress/reconstruction/report. No Production, broker,
provider, runtime change, push or deployment. See DEPTH_PLAN24.md in the round24 folder.

<!-- EN246_IMPLEMENTATION_FREEZE -->
## 2026-11-24 EN246–EN260 implementation freeze (Dev only)

Implemented 100 primary cells and their controls in the isolated round24 folder. Baseline parity:
21 complete archived records; mechanics:47 tests pass; counts-only activation receipt passes.
No new strategy financial result has been inspected. Source, effective settings, old arrays and the
supplied seconds DB are bound before scoring. Native candle fills are modeled, not exchange fills;
Nov17 development, Nov19/23 preselected question then exposed grids. EN259 depth execution is
outside the candle engine; an existing Nov17 export is being assessed separately. Legacy and
protected wallets remain separate. No Production/runtime/normal F&O change; no push or deploy.
Remaining: single frozen score, independent reconstruction, stress/restart, component and Anatomy
reports, then results commit and immediate consistency check. See
`docs/research/simulation/2026-11-24-expiry-en246/PLAN24.md` and `IMPL24.md`.

<!-- EN226_245_REVIEW_EN246_PROPOSAL_BEGIN -->
## November24 — rounds22/23 audited and EN246–EN260 proposed (Dev only)

Read docs/research/simulation/2026-11-24-expiry-en246-review/REVIEW24.md and
FAMILIES_EN246_EN260.md. Independent review:43 mechanics tests pass;939 unique
local ledgers SHA/financial checked (1553136 fee events,8602735 marks,1878 wallets);
six complete records reproduced;original screens rederived,zero nominees. Reused
financial verifier plus separate cash/lot/year identities;not a repeat of all
published signal/parity/fresh-process checks or the missing stress panel.

EN243:0006 trades68/197 NIFTY days,30 winning days,2026 -2902.47 versusP21 -6249.70;
continuous net61939.78 versus59108.88,DD4715.66 versus4175.27. Real improvement
inside the model,not qualification. Correction:EN241:0003 is+4160.36 without its
two best days (the earlier 'every cell negative' wording is too broad),but its
continuous net is-1124.86 and it halts. Profit is not ending free cash or equity.
Persistent TREND has no signed direction;four opposed stream campaigns net-1129.53,
while aligned persisted-state campaigns earn2072.25. Descriptive,not a scored fix.

Owner's full-seconds-20261124.zip:69 members/checksums and3074195 SQLite rows checked;
three completed-request expiry sessions(NIFTY Nov17/23,SENSEX Nov19),partialNIFTYNov9,
non-expirySENSEXNov23(optionsNov26). No full raw grid, no bid/ask depth. NIFTY index
has complete13:00–15:14 observation coverage;SENSEX future observations are sparse.
Counts/identity/validity only;new outcome prices/returns not studied in this review.

EN246–EN260:10 core/66 cells plus5 optional/34 cells,100 variations plus controls.
Proposed only,unimplemented/unscored. Directional state,trend age,seconds timing,
proved reversal,index-specific information,premium response,runner/risk/ticket
interactions. Rs30000 initial wallet,Rs10000 aggregate day ceiling plus cash/fees;
legacy controller preserved,matched floor arm labelled separately. Freeze before
reserved outcomes;restore stress panel;no paper/resting-fill claims from candles.

No Production inspection/edit,runtime/normal-F&O/settings/capital change,provider
calls,exports,orders,Telegram,Docker,push,deployment or forward registration.
Atlas315 unchanged. Other agents' edits preserved. This review/design is complete;
implementation and prospective testing remain separate next work.
<!-- EN226_245_REVIEW_EN246_PROPOSAL_END -->
<!-- EN226_245_COMPLETE_BEGIN -->
## November 24 — EN226–EN245 complete (auditor's 15 + owner's five slots), Dev only

Read:
- `docs/research/simulation/2026-11-24-expiry-en226/LESSONS22.md` and `VERIFICATION22.md`;
- `docs/research/simulation/2026-11-24-expiry-en241/LESSONS23.md`.

**Round 22 (EN226–EN240, the auditor's design).**
- Frozen at `f3b7d17a`, scored once (`90d527dd`).
- 85 money cells, 254 configurations, 762 ledgers. **Zero development leads.**
- EN236 / EN237 are NOT_TESTABLE (no quote packets on scored sessions).
- Checks:
  - engine22 is a hooked copy of engine21; 57 parity checks are exact (all 14 round-21 configurations on three cohorts, the keys-off references, EN187 and the raw-signal generator);
  - 33 mechanics tests (including no-lookahead on real tapes);
  - money-free calibration;
  - counts-only phase zero;
  - every ledger rebuilt, with independently written signal rechecks and fresh reruns.

**Round 23 (EN241–EN245, the owner's five learning slots).**
- Designed from the round-22 results, frozen at `09dce737`, scored once.
- 30 cells, 71 configurations, 213 ledgers. **Zero development leads.**

**Lessons (NIFTY, modelled, adverse fills; all history already exposed).**
1. **New entry signals lose:**
   - impulse onset −₹43k on 318 campaigns (the opposite side loses less: impulses fade);
   - accepted breakouts −₹12k to −₹62k;
   - swings −₹8.5k at best;
   - reversals too rare.
2. **Nothing else added value either:**
   - learned payoff models choose cash;
   - the learned hold model equals its unconditional mean;
   - context-sized adds and new contract pickers subtract;
   - an unfiltered second stream steals the parent's winners.
3. **The only new-entry positive is impulses gated by a persistent trend state:**
   - +₹14.2k on 67 campaigns in round 22;
   - all six EN241 cells positive in round 23;
   - every cell depends on its best two days.
4. **P21 + strict trend stream (EN243:0006):**
   - expiries traded 35 → 68;
   - NIFTY 2026 −₹2,902 vs −₹6,250;
   - shared account 2026 −₹839 vs −₹2,673;
   - drawdown ₹4,716 vs ₹4,175.
5. **Bigger size with a cash floor instead of the legacy permanent halt (EN242:0006):**
   - wallet ₹1,05,202 vs ₹59,109;
   - drawdown ₹12,108;
   - NIFTY 2026 −₹10,980.
   - A capital decision, not a better strategy. The legacy halt stopped a ₹5,000-cap book on 18 Jan 2024, before 28 Mar 2024.
6. **Fading impulses in choppy states fails.** The combination of size and stream does not cooperate (drawdown ₹17–19k).
7. **NIFTY 2026 losses are entries.** No rule turns NIFTY 2026 positive. SENSEX 2026 stays positive for P21 (+₹3,576).

**State.**
- No Production, runtime, normal F&O, capital or config change. Nothing deployed.
- Committed locally and not pushed (the owner's call).
- Ledgers (~0.5 GB) stay in `_local`, hash-indexed, and reproduce byte for byte.
- Other agents' unstaged doc edits are preserved.

**Owner decisions.**
1. Forward-test only EN243:0006 (P21 + strict trend stream) on unseen expiries.
2. Decide separately whether a cash floor should replace the permanent ₹4,000 halt (higher drawdown).
3. Approve recorder exports if EN236 / EN237 packet studies are wanted.
4. New NIFTY entry research, because 2026 losses come from entries.
<!-- EN226_245_COMPLETE_END -->

<!-- EN211_REVIEW_EN226_PROPOSAL_BEGIN -->
## November 24 — expiry round-21 audit and next 15-family design (Dev only)

Read docs/research/simulation/2026-11-24-expiry-en226-review/REVIEW22.md and
FAMILIES_EN226_EN240.md. Developer freeze0e5ae036/resultsfe8db9f3 validate within
their declared model:42 mechanics tests;344 unique score files/808 index records;
166788 fees,643051 marks,30108 rule checks,688 wallets;684 unique stress files;
all1028 archive members read/decompressed/hash checked;six fresh complete records
exact;zero original nominees. Reused verifier and separate cash/year checks are
disclosed. Not a rerun of all102 parity/74 fresh cases or another physical restore.

Raw NIFTY parent signals65bars/48days ->selected46bars/37days ->funded37campaigns/
35days over197sessions. Most inactivity precedes management. Cached pick uses2500
before later capital settings. Covered2026 has7funded campaigns,all losing,but
five point correctly at12min and three had positive observed liquidation marks.
March2 peaks+1059,adds at21.90/23.80,exits12.10 for-1872.33. None of the registered
grid fixes2026;this does not prove no exit can help. ATM no-fills,latency-limit
sizing,normalized65/20lots,sparse support and P-versus-cash remain explicit limits.

EN226–EN240:15 proposed families/97 variations plus controls,unimplemented/unscored.
New opportunity admissions,onset/acceptance/reversal/swing setups,incremental OI,
joint contract affordability,net-payoff forecasts,adaptive holding/context adds,
packet repricing/flow,and fixed shared-wallet/router/integration studies. Require
causal episode data,subcomponent activation,matched exposures and preserved
legacy screens;old history remains exposed. No new provider/export approval here.

No Production inspection/edit,runtime/normal-F&O/capital/config change,broker,
Telegram,Docker,forward registration,push or deployment. Atlas315 unchanged.
Other agents' working edits remain intact. Local commit/check identity in delivery.
The audit/proposal is complete;implementation is a separate next task.
<!-- EN211_REVIEW_EN226_PROPOSAL_END -->
<!-- EN211_225_COMPLETE_BEGIN -->
## November 24 — EN211–EN225 complete, Dev only

Read `docs/research/simulation/2026-11-24-expiry-en211/LESSONS21.md`, `PHASE0-21.md` and `VERIFICATION21.md`.

**Scope.**
- The other agent's ten families plus five of mine.
- Parent: EN202:0001 (early gain-only additions).
- 65 money cells, 202 configurations.
- Cohorts: NIFTY, SENSEX, SENSEX_TRANSPORT, plus BOTH (one shared account).
- Frozen at `0e5ae036` and scored once. **Zero development nominees.** All history was already studied (exposed).

**Engine and checks.**
- `engine21.py` is a hooked copy of round-20 engine20, with every new key OFF by default.
- **Parity:** 102 records are exact, including the other agent's split initial-only, add-only and joint delay records.
- **Tests:** 42 mechanics tests pass.
- **Phase zero:** counts only, and no inert cell this time.
- **Verification:** 344 unique files rebuilt (166,788 fee events, 643,051 marks, 688 wallets), 30,108 rule rechecks and 74 fresh reruns.
- **Stress:** 1,332 ledgers. Archives restore exactly.

**Lessons (NIFTY, modelled, adverse fills).**
1. **Every-expiry profit is not achievable with this parent.** It trades on 18% of expiries. All 7 NIFTY 2026 campaigns lost (P21 −₹6,250 in 2026), and no rule turns 2026 positive. SENSEX 2026 was +₹3,576.
2. **Earlier gain-only adds remain the only consistent historical gain**, and they make 2026 worse:
   - 0.125R: +₹9,997 over no adds;
   - futures 0.5-noise permission: +₹14,125.
3. **ATM adds are mostly an affordability artefact.** 19 of 35 attempts could not buy one lot at the ₹2,500 cap.
4. **Delay fragility is one runaway winner against an 8% limit.**
   - A 25% initial limit keeps it under delay (+₹24,835), but costs −₹14,859 at zero delay.
   - The EN213 rescue recovers at most +₹2,036.
5. **Winners get cut:** banking at a net arm, earned floors, tail horizons and target changes.
6. **Protected-cash floors** remove halts but raise drawdown.
7. **One shared account** smooths capital but does not fix 2026.
8. **2026 afternoons** have wider ranges and more ≥0.5% days, but not cleaner trends.
9. **EN211 / EN219 are UNAVAILABLE**: no recorded packets on scored sessions.

**State.**
- No Production, runtime, normal F&O, capital or config change. Nothing deployed.
- Committed locally and not pushed: that is the owner's call.
- Other agents' unstaged doc edits are preserved.

**Next decisions (owner):**
- measure real paper fill latency;
- approve recorder exports so EN211 and EN219 can be tested;
- run a forward or unseen-data test of the early-add lead only;
- direct new entry research, since 2026 losses come from entries.
<!-- EN211_225_COMPLETE_END -->

<!-- EN201_REVIEW_EN211_PROPOSAL_BEGIN -->
## November 24 — independent expiry audit and next ten-family proposal

Read docs/research/simulation/2026-11-24-expiry-en201-review/REVIEW21.md and
FAMILIES_EN211_EN220.md there. Independent review of developer HEAD1a41937c:
33 focused tests PASS;294 unique files/708 indexed records,62912 fee events,
308133 marks and588 wallets rechecked;10 complete records freshly reproduced;
585 unique stress files/1098 indexed cases checked;879 archive files restored.
Source freeze holds,zero original nominees. Runtime atlas315 unchanged.

Good lead survives as development evidence:0.25R gain-only adds +9048.12
independently,continuous net59108.88,increment9247.79;2026 loss/halting remain.
New fixed diagnosis separates initial-only/add-only/joint one-bar delay:
early-add increments +5601.95/+2227.06/−75.91. ATM increments remain positive
in all three. The old stress changes both buys;it does not measure live latency.
Some no-halt controllers are whole-lot unaffordable;report economic inactivity.
Smaller risk is not negative P&L by construction;ATM delta/rupee was not measured.
Inactive protection/cutoff cells are NOT_IDENTIFIED,not evidence of failure.

EN211–EN220:69 proposed configurations plus controls,not implemented/scored.
Focus real quote clocks,early gain×ATM,initial-entry rescue,thesis-aware add
protection,early banker continuation,separate add horizons,permission units,
vault-aware capital and active-lead interactions. Require before-money BOTH-
index activation/affordability/collision census and frozen source/criteria.
Separate capital-frontier results from strategy alpha;at most2 fresh-evidence
hypotheses,no qualification on exposed history. Quote families cannot be
scored from invented intraminute candles. No provider acquisition authorized.

Prior studies/source/receipts untouched. No Production/runtime/normal F&O,
capital/config,broker/Telegram,Docker,forward,push or deployment change.
Other agents' dirty tails preserved. Local review/proposal commit and immediate
consistency check recorded in delivery/local log. Next work is implementation
only when requested;the audit and this ten-family design are complete.
<!-- EN201_REVIEW_EN211_PROPOSAL_END -->

<!-- EN201_210_COMPLETE_BEGIN -->
## November 24 — EN201–EN210 addition and risk families complete, Dev only

Read `docs/research/simulation/2026-11-23-expiry-en201/LESSONS20.md`, `PHASE0-20.md` and `VERIFICATION20.md`.

**Scope.**
- Ten owner-authorized families: 79 proposed variations plus 2 pre-registered EN207:r1 cells, 236 configurations with matched controls.
- One fixed base: the round-18 staged-addition lead EN187:0012.
- Frozen at `edfa8cb6` and scored once. **Zero development nominees.** All history was already studied (exposed).

**Engine and checks.**
- `engine20.py` is a hooked copy of the corrected engine18, with every new mechanism OFF by default.
- 84 complete records reproduce the archived round-18 ledgers exactly.
- 33 synthetic mechanics tests PASS.
- Verification rebuilt 294 unique ledger files (62,912 fee events, 308,133 marks, 588 wallets) and reran 64 fresh records byte-identically.
- Stress panel: 1,098 ledgers PASS. Archives restore exactly.

**Lessons (NIFTY, modeled, adverse fills).**
1. **Earlier, gain-only additions are the best addition rule found.** EN202:0001 adds at 0.25R with no confirmation: +₹9,048 over no adds (against +₹3,316 for the round-18 lead), continuous wallet +₹9,248, lower drawdown. Breakout or progress confirmation loses money at every arm.
2. **That lead is not a candidate.** Its wallet halts in Apr 2026, 2026 is negative, and one minute of entry delay erases the benefit.
3. **ATM additions** (EN206:0002) make +₹7,299, with higher drawdown.
4. **Headroom sizing** (EN201) removes every wallet halt (the upfront book goes from −₹4,468 to +₹62,899), but it forfeits most of the upside. Wider brakes or constant size earn more per rupee of drawdown. This is a risk choice, not prediction.
5. **Rules that cut winners:** tranche stops (−₹3,516) and aggregate floors (−₹2,206).
6. **Rules that never act:** the cost cushion, later cutoffs, retries and the EN210 components. Phase zero, before any money was read, showed only 12 of 37 campaigns ever reach 0.5R of profit, and 2 reach 1R before the +100% target.

**State.**
- No Production, runtime, normal F&O, capital or config change. Nothing deployed.
- Committed locally. Not pushed, because pushing would also publish another agent's unpushed commits: the owner's call.
- Other agents' unstaged doc edits are preserved.

**Next decisions (owner):**
- measure real paper fill latency, which binds before any sizing or add rule;
- run a forward or unseen-data test of the two descriptive leads only;
- decide on NIFTY 2020–22 acquisition through the breeze skill.
<!-- EN201_210_COMPLETE_END -->

<!-- EN186_200_COMPLETE_BEGIN -->
## November 23 — dynamic-risk expiry families complete, Dev only

This completion supersedes earlier pending-score/preflight notes for EN186–200.
Read `docs/research/simulation/2026-11-23-expiry-en186-corrected/LESSONS18_19.md`
and `VERIFICATION18_19.md` in that folder. All15 families/196 variations are
implemented, scored and audited:188 primary +8 pre-financial-review EN196 cap
permutations. Both source freezes unchanged;zero joint development nominees.
No strategy, score, stress, anatomy or audit remains pending in this round.

Dynamic research allowance is shared, paid-premium/fee/pending-buy bounded,
maximum₹10,000/day;default also≤one third of opening spendable cash. No stop
or unrealized-gain risk credit;50% new-high sweep excluded from spending.
Normal F&O and live risk/configuration remain unchanged. No Production,
provider/export,broker/Telegram,Docker,forward activation,push or deployment.

Useful exposed-history lead:EN187:0012 NIFTY additions raise adverse wallet
net₹49,861.09→₹54,105.20,independent increment₹3,315.52;₹1,725.28 after removing
two best improvement days. Only nine states change,2026 worsens,and the book
halts. Simpler gain-only proof beats the added breakout confirmation. Full
cash-funded ₹7.70→₹149.10 example captures4 normalized lots/₹36,641.45 net.
Larger-risk/wider-brake totals require larger drawdowns;not entry alpha or a
qualified candidate. No historical high-P&L cell was silently promoted.

45+4 focused tests PASS;1530 archived parent arm-days exact;all2640+96 indexed
records financially checked;108 primary and108 alias full fresh reruns,all96
supplement records rerun. Independent582+24 screen checks,18 actual-tape
restart and30 mirrored call/put cash checks PASS.2250+576 stress ledgers
verified and portably archived. Every official/stress file restored into
separate caches with exact hashes. Runtime atlas315 unchanged. Full engine
suite not run for research-only changes;all history exposed/normalized lots,
dated specifications and actual multi-lot fills remain unavailable.

Original17 adapter defect/583 INVALID draft records preserved;no invalid
record reused. Corrected18 freeze66c9686a,extra8 freeze8a652c5d before primary
P&L review. Prior15/16/proposal/source artifacts preserved. New documentation
corrects dormant split-flag wording without changing frozen economic paths.
Complete anatomy,all cell/control results,attribution,lessons,archive indexes,
commands/environment/limits and artifact hashes saved. Final result commit
and immediate consistency receipt recorded in delivery/local research log.
Further proposals in the lessons file require a new registration;none was
activated here. Shared dirty tails and other agents' work remain untouched.
<!-- EN186_200_COMPLETE_END -->

<!-- EN196_CAP_SUPPLEMENT_BEGIN -->
## November23 — eight structural EN196 cap permutations registered

Supplement:docs/research/simulation/2026-11-23-expiry-en196-capacity/README.md.
Before reviewing primary18 financial results,register8 further variants within
existing owner-authorized EN196 slot:add cap5000/10000,gain permission2x/4x,
first arm.5R/1R. Shared max10000 and1250 scout unchanged. The original188-cell
registration/score untouched;196 total variants across15 families,not16families.
Structural lot arithmetic and rigid2500 add cap motivate this,not observed P&L.

Reuse unchanged corrected18 engine with supported parameters.4 focused tests
PASS;all45 base tests/source/data constraints retained. Named NO_ADD,FIXED_ADD,
SMALL_CAP controls,plus stricter same-small-cap financial/DD gate. Freeze before
supplemental scoring. At most2 unique developmental nominations JOINTLY across
both registrations;all history exposed,no qualification. Current main score
continues;next supplemental commit/check,score,audits and integrated report.
No Production/runtime,normal F&O,live capital/config,broker/Telegram,provider,
Docker,push,deployment or forward change. Dirty tails/prior sources preserved.
<!-- EN196_CAP_SUPPLEMENT_END -->

<!-- EN186_200_QUOTE_CORRECTION_BEGIN -->
## November23 — higher-capital research quote correction registered

Use docs/research/simulation/2026-11-23-expiry-en186-corrected/README.md.
Original17 source c21e0d72 preserved;its new management accepted thin-bar
closes/cash anchors. Intentional verified worker stop,exit-1;583 draft records
and all cache/logs archived with hashes and declared INVALID before P&L review.
No old partial is reused. This corrects a new research adapter,not Production
or the unchanged prior15/16 studies. Old root README/status clearly superseded.

Versioned18 strict one-lot quote eligibility,unknown progress(None),all-tranche
quote check for adds,and separate fresh admission decision mark/peak. Retain
labelled legacy bar low/close valuation;do not infer executable multi-lot bids.
Same188 variations/856 configs/615 signatures,allocation/risk/fees/criteria and
registered stress.45 mechanics tests and1530 prior archived reference arm-days
PASS;raw-array and DB parity PASS. Complete corrected freeze before scoring.

Next:commit/check,full corrected score,all independent cash/fees/inventory/
marks/wallet/support/alias and fresh reruns,registered stress,full anatomy/
components/lessons/portable archives/final commit. All history exposed;no
qualification. No runtime/normal F&O,live capital/config,Production,Docker,
broker/Telegram,provider/export,push,deployment or forward registration.
Atlas315 unchanged;prior sources and unrelated dirty work preserved.
<!-- EN186_200_QUOTE_CORRECTION_END -->

<!-- EN186_200_IMPLEMENTATION_FREEZE_BEGIN -->
## November23 — higher-capital expiry families implemented before score

Run:docs/research/simulation/2026-11-23-expiry-en186/README.md.
188 fixed cells (156 planned186–195 plus32 owner-authorized extras196–200),
856 configs/615 effective signatures.41 mechanics tests and1530 immutable
parent-reference arm-days PASS. Raw arrays match14;DB bindings match16.
Source/rules/data/fees/cash/criteria/registered stress panel frozen before
candidate financial inspection. No new success/profit claim at this phase.

New isolated actual-cash/lot engine:shared max10000 daily purchase commitment,
opening cash fraction and explicit drawdown controls,paid additions,partial
cashouts,core/wing inventory,pending reservations,JSON restart,fees per child.
No stop/unrealized-gain risk credit or recycled paid premium. Negative runaway
add fixture retained;real variable sell fees covered by proceeds,half-profit
sweep floored to paise. Early development draft/preparation receipts preserved.
Extras isolate gain-capped adds,realized/marked guards,volume-throttled size,
first/second risk earmarks and nearer-contract adds,chosen before new P&L.

Main197NIFTY/63SENSEX;24transport separate;195 secondary260-date restricted
union,no overlapping covered dates. Dated contracts/exact multi-lot execution
unavailable;normalized65/20 research only. All held dates exposed,at most2
future DEVELOPMENT nominees,no automatic qualification or forward registration.
Next:commit/check,score,independent cash/fee/marks/wallet and selection/alias
audits,registered stress,anatomy/components/lessons and portable archives.
No runtime/normal F&O,live capital/config,Production,Docker,broker/Telegram,
providers/download,push/deployment. Atlas315 unchanged,dirty tails preserved.
<!-- EN186_200_IMPLEMENTATION_FREEZE_END -->

<!-- EN186_195_10K_DESIGN_BEGIN -->
## November23 — owner-authorized10k expiry research design

New plan:docs/research/simulation/2026-11-23-expiry-en186-plan/README.md.
EN186–195:ten families,156 finite variations,controls/developer contracts.
Owner raises research daily risk ceiling to10000 on initial30000 wallet.
This is PLAN ONLY:0 new strategies implemented/scored; no runtime capital edit.
Default proposal caps at one third opening spendable wallet,also10k ceiling;
legacy absolute drawdown brakes preserved as primary control.195 explicitly
compares wider research brakes; never silently changes live risk/halts.

Families separate scale/lot caps,earned additions,partial banking,coherent net
thresholds,nearer contracts,partial de-risking,bank core/tail wing,realized-profit
replacement,state allocation and wallet survival. Total day commitment includes
all paid premiums and fee reserves; no stop/unrealized-gain credit,no recycled
purchase commitment,no per-leg/per-index second10k budget. True cash/multi-lot
inventory adapter required; old single-parent engine cannot support adds as-is.

Prior source/8 archived records rechecked,156-cell grid and links PASS. Literal
7.70 normalized lot reserve fits4/19 lots under2500/10000; capacity not proven.
The old one-lot cap was deliberate. Larger profit against smaller size alone
is capital scaling,not proof of improved entries. All old history exposed;
dated-contract/quote coverage limitations retained. Max2 future development
nominations,none qualified or registered by this design. Primary-source research
and acceptance/rollout saved. Evidence helper only,no candidate execution.

Design complete. Remaining:versioned inventory/risk/policy implementation,
acceptance/parity/preflight,commit actual source/settings/data freeze before
new score,independent finance/selection audits and anatomy/components/lessons.
No Production/runtime,normal F&O,capital setting,forward registration,Docker,
broker/Telegram,provider/download,push or deployment. Atlas315 unchanged.
Prior studies and unrelated dirty work preserved. Local commit consistency
checked immediately; identity in delivery and local receipt.
<!-- EN186_195_10K_DESIGN_END -->

<!-- EN171_185_RESULTS_COMPLETE_BEGIN -->
## November23 — EN171–185 implementation, score and audits complete

125 fixed variations in15 families (80 main plus45 separately registered extra).
Both frozen before financial review; extras frozen before main results read.
Source commits b3e3746f,5e1e6a63,c3755060. Results:1728 ledger records including
aliases;61 tests PASS;4329 legacy/3738 strict reference arm-days;absolute cash,
fees,reserves,wallet/marked-equity plus independent classification/alias audits
PASS. Portable archive missing-cache rehearsals PASS. No qualifying nomination.

Start docs/research/simulation/2026-11-23-expiry-en181/LESSONS15_16.md and
VERIFICATION15_16.md; main/extra anatomy and full component tables saved.
Lease-only180:0003 NIFTY adverse continuous22689.30 versus matched14271.75;
three changed parents,paired gain without best=-48.66. SENSEX6022.51 versus
4158.03 on four changes; recent check fails. Ordinary/adverse threshold paths
can differ materially; adverse is a stress scenario,not a worst-case bound.
No promotion from those descriptive figures. Banker-wide tails fail; shared
covered-date wallet helps but lacks sufficient trades/calendar coverage.

Registered diagnostic strict-runner correction preserves raw15 and proves all
1104 non-reference records/candidate economics/nominations unchanged; corrected
six N/B1 diagnostic refs separately. Report-only labels/table escaping explicit.
EN179 quote finance inconclusive:one expiry cannot meet10-expiry minimum.
Dated-lot/cost history unavailable; normalized minute research only. All held
history exposed. No further tuning/new slots hidden after financial inspection.

Implementation/scoring/audits/anatomy/components/lessons/archives/handover done.
Remaining evidence:fixed prospective comparisons,complete dated contracts and
session coverage,matched execution,eligible quote exits; no deployment queued.
No runtime/config/migration,normal F&O,capital/registration,Production,Docker,
broker/Telegram,provider/download,push or deployment. Atlas315 unchanged.
Prior archives and unrelated dirty work preserved. Local result commit and
immediate postcommit consistency are recorded in delivery/_local receipt.
<!-- EN171_185_RESULTS_COMPLETE_END -->

<!-- EN181_185_SOURCE_FREEZE_BEGIN -->
## November23 — five extra families independently registered before review

Run:docs/research/simulation/2026-11-23-expiry-en181/README.md.
45 variations181–185,240 configs/142 signatures,21 new mechanics tests and
3738 exact prior15 strict-reference arm-days PASS. Data/rules/spec/criteria
frozen before reading15 financial output. Main15 score completed1128 ledgers;
its absolute verifier runs separately.125 variations across both rounds.
185 uses260 covered dates,one index/date/one30000 wallet; priority axis inert
because main dates do not overlap. Restricted calendar,not full-system coverage.

Source review finds15 strict native clock can time-stop an already-banked
split runner. Versioned manage16 fixes it; originals immutable. Registered
reference_audit16 must prove candidate/control books never enter that branch,
correct REF:N/B1 separately and retain identical candidate checks/nominations.
Independent gate/support/joint-nomination and fresh canonical-alias audits
registered before review. At most2 unique DEVELOPMENT nominations overall.
Next: committed-source check,extra score,all audits,corrected reference view,
anatomy/components/lessons. No financial success/qualification implied.
No runtime/config/migration,normal F&O,capital/registration,Production,broker/
Telegram,Docker,providers/download,push or deployment. Atlas315 unchanged;
unrelated dirty work preserved. Extra source/results stay separate from15.
<!-- EN181_185_SOURCE_FREEZE_END -->

<!-- EN171_180_CANONICAL_FIX_BEGIN -->
## November23 — late-control cache distinction corrected before its score

Source review before financial inspection found176 LATE_ONLY's second trade
can differ by late_permission after a first late loss. Canonical identity now
retains that field. No strategy rule,parameter,data,risk or screen change.
40 tests pass,including an explicit second-late-trade regression. Original
freeze retained; canonical-correction15.json binds exact changes and42 completed
171 ledger hashes/signatures. The verified own research worker was intentionally
stopped(exit1); same checkpoint/started marker resumes,not a fresh experiment.

Run:docs/research/simulation/2026-11-23-expiry-en171/README.md.
434 configs/381 canonical signatures;4329 original parity arm-days still apply.
Next: corrected-source commit/check, resumed score, independent verification,
anatomy/components/lessons. No financial outcomes inspected to tune this fix.
No runtime/config/migration,capital/registration,normal F&O,Production,provider,
push or deployment change. Atlas315 modules unchanged; dirty tails preserved.
<!-- EN171_180_CANONICAL_FIX_END -->

<!-- EN171_180_SOURCE_FREEZE_BEGIN -->
## November23 — EN171–EN180 implemented and frozen before scoring

Owner authorizes ten families plus up to five additional useful families.
New run:docs/research/simulation/2026-11-23-expiry-en171/README.md.
80 nominal cells,434 configurations/380 canonical signatures;39 mechanics
tests and4329 original reference arm-days PASS. Strict elapsed-time track
isolated from legacy parity. Native strategy/selector/cost/risk functions
reused; arrays match prior frozen data. Full rule/source/data/criteria freeze.
No candidate financial outcomes inspected before this source registration.
Only one prior exported expiry supports quote179; financially inconclusive,
no fabricated minute/queue score. Dated-contract costs unavailable; normalized
lot study explicitly labelled. Original freeze and receipt-only test-history
correction preserved; no financial code/settings/data changed by correction.

Next: committed-source check, checkpointed score, independent cash/fee/quantity/
reserve/clock/wallet/marked-DD audit and per-family fresh reruns/reports.
Extra181–185 need separate pre-score registration if motivated by results.
All dates exposed; no historical qualification or live promotion promised.
No runtime/config/migration, normal F&O, capital/registration, Production,
broker/Telegram,Docker,providers/download,push or deployment change.
Atlas regenerated,315 runtime modules unchanged. Other dirty work preserved.
<!-- EN171_180_SOURCE_FREEZE_END -->

<!-- EN171_180_RESEARCH_PLAN_BEGIN -->
## November23 — EN171–EN180 researched specification complete, unscored

Owner requested ten next families after557115e7. New specification:
docs/research/simulation/2026-11-23-expiry-en171-plan/README.md.
Ten bounded mechanisms/80 variations, exact state transitions/controls,
primary-source research and stronger nomination/qualification protocol.
16 old records/six paired contrasts and old verification bindings validated;
new family enumeration/link/evidence hashes PASS. No new strategy implemented
or scored. More holding permission, rather than the floor formula alone,
explains most163 improvement; sixteen positive native TIME exits broaden the
next continuation question. SENSEX confirmation/strike effects remain small-
sample hypotheses. Shared wallet gain largely exceeds independent entry gain.

Before implementation/scoring: versioned exact-clock contracts; normalized
parity plus separately supported dated-lot/cost track; blind state-activity/
affordability/alias checks; tests/reference parity and source/data freeze.
No lowered support floors or post-score controls promoted. At most2 unique
economic candidates; no existing-data claim of reliable qualification.
179 needs qualified quotes; missing evidence remains unavailable/inconclusive.
FAMILIES.md/PROTOCOL.md/RESEARCH.md contain the developer handoff.

Only Dev research helpers/docs, no runtime/config/migration/capital, live
registrations, normal F&O, Production, providers/download, push or deployment.
Atlas regenerated,315 runtime modules unchanged. Final identity is the commit
containing validation.json. Other agents' dirty work preserved. Rollback of
this planning slice has no live effect. Next: implementation, not promotion.
<!-- EN171_180_RESEARCH_PLAN_END -->

<!-- EN161_170_FINAL_RESULTS_BEGIN -->
## November23 — EN161–EN170 development research complete

Supersedes the earlier awaiting-score notes below. All ten families/80 cells,
250 controls and11 references scored;959 policy/cohort ledgers archived.
39 tests,1962 original reference arm-days,68 fresh record reruns plus one
SENSEX lead rerun pass;1906 wallet paths/186984 marks reconcile independently.
All six verification receipts PASS. Atlas regenerated,315 modules unchanged.

Results:docs/research/simulation/2026-11-21-expiry-en161/LESSONS14.md.
EN163:0008 captures a modeled19.36x premium tail, but loses without its best
day. Six-trade SENSEX EN166:0004 is a post-score lead, not qualification.
Formal nomination EN162:0006 is retained, not recommended: its own controls
are better. No strategy dominates existing best books. All dates exposed.
No live promotion, capital/registration/config/migration, normal F&O/runtime,
Production edit, download, push or deployment. Local Dev research only.

Source freeze0ce9ee3c, metadata correction48001e89, pure cache5d6f553c.
Final commit is the Git commit containing STATUS14.md/archive. Original
financial ledger/criteria unchanged; intentional slow-worker pause disclosed.
README.md/VERIFICATION14.md contain reproduction, limitations and receipts.
Remaining: genuinely new preregistered evidence, not more same-data selection;
model context namespace must be registered before future supported training.
Other agents' dirty work preserved. Research rollback has no live impact.
<!-- EN161_170_FINAL_RESULTS_END -->

<!-- EN161_170_PURE_CACHE_BEGIN -->
## November21 — pure research cache verified, checkpoint preserved

fast14.py memoizes immutable rules by full configuration and read-only signal
arrays on their owning frozen tapes, never by unowned object IDs. All80
synthetic receipts and3 completed real NIFTY ledgers match byte-for-byte.
Original score checkpoint165 completed ledgers/started marker is preserved;
resume same frozen grid with fast14.py score. Four cache regressions pass.
MODEL_SCOPE14.md records pre-financial support limits: EN168 cannot reach
100 states; do not relabel fallback banking as successful learned decisions.
Original financial policies, data, parameters and pass gates unchanged. No
Production/runtime/normal F&O,push or deployment changes.
<!-- EN161_170_PURE_CACHE_END -->

<!-- EN161_170_ACTIVITY_REGISTRATION_BEGIN -->
## November21 — actual management-state counter correction registered

Source review during frozen scoring found custom-exit-name activity can omit
an armed extension closed later by a native stop or a native-exit replacement.
ACTIVITY14.md/freeze-activity14.json bind a separate metadata-only annotation
view before financial inspection. Four regressions pass. Original raw score,
financial policies, execution, parameters and support thresholds are unchanged;
only actual state activation is measured as the existing contract requires.
Next: exact frozen163 replay/receipt match, final gate rederivation and reports.
No runtime,normal F&O,Production,push/deployment changes.
<!-- EN161_170_ACTIVITY_REGISTRATION_END -->

<!-- EN161_170_IMPLEMENTATION_FREEZE_BEGIN -->
## November21 — EN161–EN170 implemented and frozen before scoring

New research folder:docs/research/simulation/2026-11-21-expiry-en161/.
IMPL14.md binds80 cells,250 controls,11 references;31 tests and1962 literal
S/T/B1 arm-days pass. Raw arrays match prior freeze. Initial selector dispatch
parity failure was corrected before freeze and recorded. Prefix-cache isolation
integrated. Main and supplementary freezes bind code/data/guards; no candidate
financial score yet. Next: guarded checkpointed score, independent cash/fees/
wallet/marked-equity/model-panel checks and anatomy/components/lessons.
All sessions exposed; at most2 development nominations, no live qualification.
No provider acquisition,runtime/normal F&O,configuration/migration,registration,
Production,push or deployment change. Atlas regenerated,315 modules unchanged.
<!-- EN161_170_IMPLEMENTATION_FREEZE_END -->

<!-- EN161_170_FAILURE_AUDIT_BEGIN -->
## November21 — expiry failure audit complete; ten families proposed

AUDIT.md and FAMILIES_EN161_EN170.md in
research/simulation/2026-11-21-expiry-failure-audit-en161 explain the evidence.
Native reset-day replay captured a7x premium cashout; continuous E03.2 was
halted then, while S/T had no signal and bank all near2x.119/120 supported
round13 cells have positive adverse wallets, but no qualified replacement.
New defect: discarded prefix tapes can reuse IDs and retrieve stale signal
cache arrays. Versioned prefix14 isolation passes66 real-prefix comparisons;
7 new tests and43 prior regressions pass. Frozen minute P&L remains unchanged.
Receipt audit checks900 parents/1869 events,1973 Decimal fees and4 fresh
March28 references. Hindsight opportunity holds expose a horizon mismatch,
not a profitable predictor. EN161–EN170:80 proposed cells, no new score.
Separate entry/exit,risk and combination criteria are specified prospectively;
old gates are not relaxed. No runtime/config/migration/registration,normal
F&O,Production,provider acquisition,push or deployment changes.
<!-- EN161_170_FAILURE_AUDIT_END -->

<!-- EN146_160_FINAL_SECTION_BEGIN -->
## November20 — EN146–EN160 scored and verified, no nomination

Research docs/research/simulation/2026-11-20-expiry-en146/LESSONS13.md,
ANATOMY13.md,COMPONENTS13.md,VERIFICATION13.md record final behavior.
162 candidates (120 minute-supported,42 source-gated),392 controls,7 references.
587 cohort ledgers including108 aliases; studied history only.43 tests,
2553 predecessor arm-days,587-ledger verification/63 fresh reruns and72-view
budget-correction verification/5 complete policies pass. Final nominee NONE.
EN152 saves603.34 and EN159 adds993.42 on one historical trade each; inadequate
support. EN148 reset-day budget correction and native sweep-verifier rounding
fix are disclosed separately; frozen sources/raw score retained. Portable full
archives restore with record hashes. No runtime/config/migration/registrations,
normal F&O,Production,push or deployment changes. Remaining: fresh evidence,
synchronized fine-time sources/volume units and constituent packets. This
final status supersedes the historical frozen/scoring notes below.
<!-- EN146_160_FINAL_SECTION_END -->

<!-- EN146_160_RISK_AUDIT_SECTION_BEGIN -->
## November20 - independent risk-budget dispatcher correction registered

SELF_AUDIT13.md records a source-only finding before candidate financial
inspection: EN148 wallets taper correctly but independent experiments ignored
its configured day ceiling/static fraction. A separately frozen correction
preserves raw outputs, wallet paths, all parameters and nomination gates.
Three pure budget tests pass. Full-ceiling risk-only policies have no independent
reset-day alpha; report capital-path effects without weakening the old gate.
Score remains checkpointed; no runtime/Production/registration/push changes.
<!-- EN146_160_RISK_AUDIT_SECTION_END -->

<!-- EN146_160_FROZEN_SECTION_BEGIN -->
## November20 - EN146-EN160 implemented/frozen, not scored

Research:docs/research/simulation/2026-11-20-expiry-en146/IMPL13.md and STATUS13.md.
162 cells,392 controls,7 references;120 M-scored candidates planned,42 fine/stock
source-gated. Common cumulative fine executor fixes per-second credit reset;
causal components tested without claiming real fills or historical performance.
40 tests/120 synthetic family cases and2553 predecessor arm-days pass; source
arrays reproduce. freeze13.json binds124 sources/data/registry/procedure.
No candidate score yet. Next: checkpointed score, independent verification,
anatomy/components/lessons. No acquisition, runtime/config/migration, normal
F&O, E03.2/EN55 registration, Production, push or deployment changes.
<!-- EN146_160_FROZEN_SECTION_END -->

<!-- EN146_155_REVIEW_PROPOSAL_SECTION_BEGIN -->
## November20 - round12 revalidated; EN146-EN155 proposed, not implemented

Independent review and receipts:docs/research/simulation/2026-11-20-expiry-en146/.
78 archive identities,40 tests,577/80 ledgers,36762 parent cashflows,12 fresh
policy reruns and8 corrected native-wallet scenario reruns pass. No nominee.
New execution probe shows minute/fine liquidity-credit aggregation differs;
EN137/EN142 differences cannot be attributed solely to timing. Fix a versioned
common executor before another fine-time score. Old archives unchanged.
Successor:docs/EXPIRY_RESEARCH_EN146_EN155.md;ten families,124 nominal cells,
causal timing/contract/management/risk studies with bounded controls/source
and mechanism gates. No implementation, score, acquisition, forward registration,
runtime/normal F&O/Production/push/deployment change. Atlas scope unchanged.
<!-- EN146_155_REVIEW_PROPOSAL_SECTION_END -->

<!-- EN136_145_RESULTS_SECTION_BEGIN -->
## November20 - EN136-EN145 complete, no nomination (Dev research only)

LESSONS12.md and ANATOMY12.md in docs/research/simulation/2026-11-18-expiry-en136/
record all124 cells,432 controls,6 references;577 original ledgers and80
supported-fit controller ledgers. Final eligibility:evaluation12-v2.json;NONE.
40 tests,2553 predecessor/archived daily checks,36762 cashflow identities,
45 original plus6 supported-fit fresh reruns and70491 shipped-fee checks pass.
Interrupted-score recovery and source/evaluation/reference corrections retained
in RECOVERY12/FINAL_AUDIT12. Raw native wallet columns are invalid; corrected
reference wallets exactly reproduce round11. OI innovation has higher historical
wallet profit but loses recent money and cuts winning net versus its own base.
Additional fixed SENSEX transport24/44 dates,one identical trade;November19
source-excluded. No profitability/forward qualification claimed. No new calls,
runtime/normal F&O/registration/Production/push/deployment changes. Atlas315,
unchanged. Final status and verification commands:STATUS12.md/README.md.
<!-- EN136_145_RESULTS_SECTION_END -->

<!-- EN136_145_COUNTER_SECTION_BEGIN -->
## November20 - controller mechanism counter corrected before financial inspection

EVALUATION12_V2.md preserves the source-proven zero-counter defect in the old
nomination view; evaluate12_v2 counts actual supported changed decisions at the
same5-decision/20-parent floors. Two pure tests pass. Original policies and
prior score/evaluation views unchanged. EN145 same-delay controls do not
isolate direction from timing; no such attribution permitted. Research only,
no runtime/Production/registration/push/deployment change. Score still running.
<!-- EN136_145_COUNTER_SECTION_END -->

<!-- EN136_145_RECOVERY_SECTION_BEGIN -->
## November20 - EN136–EN145 interrupted-score recovery frozen

The fde5939d original score marker survives without completed results or a live
process. RECOVERY12.md documents attempt2, checkpointed deterministic recovery,
original versus supported-fit controller views and stricter transport exclusions.
Frozen strategies/data/grid unchanged.38 mechanics/recovery tests pass.
No financial result read before this source/evaluation correction freeze.
Next: recover original score, corrected evaluation, fixed SENSEX controls,
independent verification and anatomy. Research only; no extra calls, runtime,
normal F&O, E03.2/EN55 registration, Production, push or deployment changes.
<!-- EN136_145_RECOVERY_SECTION_END -->

<!-- EN136_145_FROZEN_SECTION_BEGIN -->
## November19 — EN136–EN145 implemented and frozen, not yet scored

Research only: docs/research/simulation/2026-11-18-expiry-en136/IMPL12.md.
124 cells,432 controls,6 references.33 tests;2553 predecessor arm-days and2553
archived daily checks pass; sealed arrays reproduce round11. Final freeze12.json
binds sources/data/registry/procedure before scoring. Archive CRC/34 checksums
pass; actual option seconds on2 NIFTY/1 SENSEX dates, SENSEX OI unavailable.
Original proposal status is superseded by STATUS12.md; source gates stay typed.
Next: one-shot score, fresh independent verification and full anatomy/lessons.
No new calls, runtime/config/migration, normal F&O, E03.2/EN55 registration,
Production edits, push or deployment. Atlas regenerated,315 modules, unchanged.
<!-- EN136_145_FROZEN_SECTION_END -->

<!-- EN136_145_PROPOSAL_SECTION_BEGIN -->
## November 18 - EN136–EN145 proposed after round11, not implemented

Developer specification: docs/EXPIRY_RESEARCH_EN136_EN145.md. Ten families,
124 nominal variations, explicit controls/source/rolling-support gates and
separate mechanism/forward/production verdicts. Preserve frozen round11:
no nominee; banking/asymmetric-OI/runner leads remain unproven, recently losing.
Data priorities for November19: docs/research/simulation/2026-11-18-expiry-en136/DATA_REQUEST12.md.
Maximum4800 shared Breeze attempts,200 untouched reserve; missing underlying
minutes, remaining older SENSEX afternoon chains and synchronized seconds at
actual anchor contracts. A new dated supported target is needed; no calls made.
Proposal/readme/status/source/validation records in the new en136 folder.
No research score, implementation, runtime/config/migration, normal F&O,
E03.2/EN55 registration, Production edit, push or deployment in this task.
<!-- EN136_145_PROPOSAL_SECTION_END -->

<!-- EN126_135_RESULTS_SECTION_BEGIN -->
## November 18 - EN126-EN135 scored once and verified (Dev research only)

Results: docs/research/simulation/2026-11-18-expiry-en126/ANATOMY11.md;
all cells: ANATOMY11-tables.md; matched components: COMPONENTS11.md and
components11.json. Freeze/source commit: c002d8dfba2e820d4580004f4011c3e4c8f12d82.
140 declared variations; 670 applicable configuration ledgers;
572 unique semantic calculations. Frozen nomination:
NONE. Development on studied history only, no qualification.
Verifier PASS: 670 ledgers, independent parent cashflow identities,
42 sampled fresh reruns, nomination eligibility/ranking/dedup rederived.
Source/cost/data/coverage and limits: IMPL11.md, STATUS11.md, receipts.
No runtime/config/migration, broker/acquisition, normal F&O, E03.2/EN55
registration or Production change. No deployment. Atlas regenerated, unchanged.
<!-- EN126_135_RESULTS_SECTION_END -->

<!-- EN126_135_FROZEN_SECTION_BEGIN -->
## November 18 - EN126-EN135 implemented and frozen, not scored

Research in docs/research/simulation/2026-11-18-expiry-en126/. IMPL11.md binds
140 cells,452 controls,5 references. Corrected pending exits and actual-book
controller feedback, strict full-premium/daily-loss reserve and unique-policy
nomination checks. EN131 is implemented/tested but packet-source-gated.
Acceptance: 31 synthetic tests, 1371 reference arm-days,
9 execution prefixes and 9 restart checks pass.
Frozen 93 source/procedure files and two sealed data files,197 NIFTY/63
SENSEX studied expiries. No candidate score yet. Next: one-shot score, fresh
verification, anatomy/component ledger, honest qualification verdict.
No runtime/config/migration, broker/acquisition, normal F&O, E03.2/EN55
registration or Production change. Atlas regenerated, unchanged. Dev only.
<!-- EN126_135_FROZEN_SECTION_END -->

<!-- EN126_135_REVIEW_SECTION_BEGIN -->
## November 18 - Round 10 audited; EN126-EN135 proposed, not scored

Independent review: docs/research/simulation/2026-11-18-expiry-en126/REVIEW11.md.
Round-10 freeze (79 files, 2 data files) matches; 26 mechanics tests, 525 ledger
identities, 69 sampled reruns, 14 selections and 8 reference wallets pass.
Unstressed headline arithmetic reconciles. Synthetic reproductions identify a
delayed-sale future-price/early-state defect and EN120 switching memory without
actual book feedback. Correct these in a versioned research successor. Duplicate
EN115 nominations also require separate mechanism/deployable comparators and
unique-policy selection. Preserve archived results and registrations.

Banking at eight minutes adds 4,409.49 adverse; bank-all/twelve adds 7,338.60
against original EN87, including a holding effect. Same-hold twelve-minute
banking effect is 5,413.60. Longer holding raises measured drawdown. Sixteen
calls-only OI structural pairs improve but reuse the same opportunities.

Developer proposal: docs/EXPIRY_RESEARCH_EN126_EN135.md. Ten families, 140
declared variations before controls/dedup (128 bar, 12 packet-gated). Prioritise
EN126 banking, EN129 asymmetric OI and EN130 contract economics; implement the
research corrections before another score. All existing sessions remain studied.
No new strategy implementation/score, runtime/config/migration, acquisition,
normal F&O, E03.2/EN55 registration or Production change. Atlas regenerated,
unchanged. Review/proposal local Dev commit only; no push/deployment by this
review. Exact status/commands/limits: STATUS11.md and receipts in that folder.
Previous author's COMPONENTS10/README/shared-summary work remains open.
<!-- EN126_135_REVIEW_SECTION_END -->

<!-- EN111_120_REVIEW_SECTION_BEGIN -->
## November 18 - Round9 independently reviewed; EN111-120 proposed, not scored

Dev-only independent review: docs/research/simulation/2026-11-18-expiry-en111/REVIEW10.md.
Frozen70-file/source and2-data manifests match;17 mechanics tests,304 ledger
identities and32 sampled configuration reruns pass. No headline P&L correction.
Two research defects remain for the next version: VOTE2 source dependencies and
fee-free missed-arm markout wording. Preserve all archived freezes/results.
Sparse support is not the only failure: patient/scout policies also lose.
EN87 remains an unproven conditional lead, not a qualified OI edge.

Successor: docs/EXPIRY_RESEARCH_EN111_EN120.md. Ten FAMILY grids,138 policy
cells (126 bar,12 packet-gated) before controls; joint contract/target/hold first,
then causal adaptive management/state/action policies, under one fixed wallet.
Developer must preflight activation, units, duplicates, sources and support
before a new implementation freeze/score. Existing E03.2/EN55 unchanged.
No runtime/source-atlas scope, config, migration, recorder, acquisition, normal
F&O or Production changes. Production checkout55b5e942 read-only, not newly
runtime verified. Local review/proposal commit only; not pushed or deployed.
Verification commands/limits/status: PLAN10.md, STATUS10.md and JSON receipts.
<!-- EN111_120_REVIEW_SECTION_END -->

<!-- EN96_110_RESULTS_SECTION_BEGIN -->
## November 18 (night) - Round 9: EN96-EN110 families scored once; no strategy qualifies, no champion (research only, Dev; nothing deployed; Production stays 55b5e942)

**Owner (Nov 18):** implement the auditor's family handoff EN96-EN105 (`docs/EXPIRY_RESEARCH_EN96_EN105.md`) plus five families of mine; each slot is a family of variations.

**Work** (`docs/research/simulation/2026-11-18-expiry-en96/`):
- `IMPL9.md` frozen at `99958d97`, then scored once.
- Write-ups: `ANATOMY9.md`, `COMPONENTS9.md`, `ANATOMY9-tables.md`.
- Ledgers: `results9.json`, `anatomy9.json`, `trials9.jsonl`.
- `verification9.json` PASS; `post9.json` holds labelled post-score diagnostics.

**Scope:**
- 318 cells (231 auditor + 87 own), 36 controls, 8 references.
- 286 NIFTY configurations scored (181 distinct ledgers).
- 268 SENSEX OI cells null; 12 EN99 packet cells source-gated.

**Outcome:**
- The chronological Stage B selection fell back to EN87 in most folds: EN87 funds 7-10 parents per 60 sessions, below the registered floor of 10.
- Labels: INCONCLUSIVE - support for 13 families; NO IMPROVEMENT for EN106 and EN109. No champion; `registration9/` is empty.

**Full-grid mechanisms** (descriptive, studied data):
- OI agreement is robust to the basket: 12 of 18 representations give identical ledgers.
- A moderate band (p60-70, L10-15) is slightly better than EN87.
- A nearer one-lot contract gives +5,600 on EN87's 25 clocks, mostly in 2025.
- A first target of +150% gives +5-6k, from 4 trades. The same trades gain identically in E03_env, so it is not information-specific.
- Holding 12 minutes gives +9.8/session.

**Inert by construction:**
- EN98: the extension caps sit below every E03 entry (2.5-7 ATR).
- EN102: the OI exit never fires.
- EN103: one-third = one-half under the three-lot cap.

**Rejected:** patient entries, scouts, OI and price-damage exits, second sources, looser timing (even with OI), and graded size. OI on native E03.2 is also rejected: the gate removes its winners, the veto is about native, and the wallet still halts.

**Inference:** descriptive only. The family max-t and Holm over-reject on skewed nulls, and this was calibrated before the score.

**Verification:** parity 15,342 arm-days 0 mismatches; 11 reference reproductions exact; 972 causal prefix checks; 17 mechanics tests; truncated selftest; verify9 PASS (304 ledger identities, 32/32 fresh-process reruns, Stage B re-derived, 268 null SENSEX OI cells). No full engine suite run: research files and docs only.

**Next (owner's decision):** sessions never studied. NIFTY 2020-22 expiry afternoons with OI, through the download skill, could test one registration: EN87 plus target 150% / nearer contract / 12-minute hold. A forward test at EN87's pace needs about 158 expiries.

**State:**
- Dev research files and docs only; pushed to `codex/production-correction-hedge-p0`. The auditor's local commits `a5115893`/`cceabe62`/`366d0b0d` are included.
- No engine, configuration, `.env`, scheduler or Production change. Atlas unchanged (no engine source changed).
<!-- EN96_110_RESULTS_SECTION_END -->

<!-- EN96_105_FAMILY_SECTION_BEGIN -->
## November 18 - EN96-EN105 family-search handoff (proposal only)

Owner clarified that each slot explores multiple declared variations and
parameter checks, with full component anatomy. Developer specification:
`docs/EXPIRY_RESEARCH_EN96_EN105.md`; plan/inventory/source review:
`docs/research/simulation/2026-11-18-expiry-en96/`. Ten families contain
219 bar-policy plus12 packet-execution configurations before controls and
deduplication. None run or qualified. Prior round8 is saved in a5115893 /
cceabe62; frozen results and source remain unchanged. All existing history
is development data. Full search is registered before scoring; at most two
new champions may then receive separate fresh prospective registrations.
EN87 is the conditional-information lead; selective continuation, damage
confirmation and whole-lot sizing target useful parts of failed families.
Next: implement versioned research adapters/grids, parity and causal checks,
freeze, score all declared variants, retain every outcome in ANATOMY9 and
COMPONENTS9. No runtime/config/migration, Production, broker, acquisition or
existing E03.2/EN55 forward-registration change. Local Dev documentation
only, not pushed/deployed. Atlas unchanged because source is unchanged.
<!-- EN96_105_FAMILY_SECTION_END -->

<!-- EN86_95_CODEX_SECTION_BEGIN -->
## November 18 - EN86-EN95 developed and scored by Codex; no promotion

Research only, Dev. Rules/source frozen and committed as a5115893 before the
single full score. Full record: `docs/research/simulation/2026-11-18-expiry-en86/ANATOMY8.md`;
reviewed practical findings: `LESSONS8.md` in that folder; machine ledgers:
`results8.json`, `anatomy8.json`, `verification8.json`. Every historical date was
already studied. E03.2, EN55, normal F&O and Production remain unchanged
(Production checkout55b5e942); no download or broker/Telegram/scheduler action.

EN87 is the useful unproven development lead: NIFTY +6,114.14 ordinary / +5,840.68
adverse, matched E03 +3,006.43 / +2,245.82; without best2 +2,644.90; continuous
30,000-wallet net +5,305.89 and liquidation DD2,448.21. It still loses in2026,
its paired confidence interval includes zero and Holm18 p=1. It is less active
(25 parents/197 expiries), likely too sparse to reach20 parents within100 future
expiries. No qualification or main-book replacement. EN91's +18,686.48 restarted-
session sum fails continuous-wallet survival (-3,972.02, halt2024-05-23). Other
primaries fail or lack support; SENSEX OI-dependent cells DATA UNAVAILABLE.

Checks:24 mechanics tests plus3 reporting checks;2,340 control arm-days/equal
orders;216 causal prefixes;51 chronological models/6 prefix forecasts;196
financial identities,2,603 parents,5,363 order events and1,773 primary-day replays.
Forward rehearsal:97 eligible arm-days equal the score; rerun adds zero. Four
1,000-path null calibrations and802 recorder chunk hashes checked. No full
engine-suite claim: runtime source untouched; atlas excludes research helpers.

Infrastructure is versioned, not patched into old frozen studies: explicit OI
snapshot, remaining-quantity liquidation, conditional passive proxies and
transactional forward receipts. Reporting adapter `review8.py` marks unavailable
money null and separates the tail-screen label from wallet rejection. No frozen
strategy/source/result was changed after scoring. Next: prospective source
validation and unchanged shadow comparisons through the explicit calendar/sealed
snapshot runner; no automatic production deployment. Local work only, not pushed.
<!-- EN86_95_CODEX_SECTION_END -->

## November 18 (evening) - Round 7: EN71–EN85 scored once; no strategy passes; option-market flow shows side information that does not pay; fill-estimator v2 erratum (research only, Dev; nothing deployed; Production stays 55b5e942)

**Owner (Nov 18):** run the auditor's EN71–EN80 handoff (`docs/EXPIRY_RESEARCH_EN71_EN80.md`; audit `docs/research/simulation/2026-11-18-expiry-review-en71/AUDIT.md`) plus five slots of mine, aiming to beat E03.2.

**1. Erratum to round 6** (`2026-11-18-expiry-en56/ERRATA-20261118b.md`). All four audit findings were verified and agreed with.
- **F1, the EN58 price-through fill estimator.** It accepted pre-arrival last trades. It is repaired as estimator v2 in `2026-11-18-expiry-en71/pk7.py` (post-arrival evidence; LOWER / QUEUE / UPPER bounds).
  - On Nov 17, P0's fills stay at 44/50 under every bound. 16 fill times are later. The conclusion is unchanged.
- **F2.** 49.5% "direction right" was 50% by construction.
- **F3.** Live paper cannot confirm queue fills.
- **F4.** EN60, EN61, EN68, EN69 and EN70 now carry narrower statements.

**2. Round 7** (`docs/research/simulation/2026-11-18-expiry-en71/`):
- `PLAN7.md` frozen `47a29999`; `score7.py` scored once; `ANATOMY7.md`.
- **Matched envelope.** ₹2,500 parent and ₹2,500 day room; realised losses consume the room. Two parents a day, decisions 13:00–14:29.
- **Harness.**
  - `run_day7` equals `run_day6` on 24,180 arm-days; 222 causal checks; mechanics and known-signal checks.
  - All-session futures store (`fut7.py`).
  - The pinned Production N11 source (`55b5e942`) runs in an isolated process (`n11x.py`).
- **Statistics.** Week-block sign-flip test plus block-bootstrap interval, Holm across 24 hypotheses.
  - Harness calibration: null rejection 1 of 20; a planted ₹100/trade edge detected 3 of 20 (low power).
- **Verdicts.** All 19 testable Holm p-values are 1.0.
  - PROTECTION-LIKE (NIFTY): EN72 scout, EN81 one bar later, EN84 participation gate. None is alpha.
  - FAIL: EN73 ridge, EN75 synthetic forward, EN76 N11 transfer, EN83 OI flow.
  - INCONCLUSIVE: EN78, EN79, EN82, and the SENSEX E03-derived cells.
  - DATA UNAVAILABLE: EN74, EN77, and EN83 on SENSEX.
- **Findings.**
  - **EN71.** At an arbitrary 5-minute clock, direction must be right about 61% of the time to break even at bar fills, and about 70% one bar late. E03's own clocks earn even at a coin toss, but only at the next bar.
  - **EN75 and EN83 (NIFTY)** beat their random-side nulls' 90th percentile, and OI beat the price sign at the same bars in every year. But the two overlap (same side on 81 of 93 sessions), are about 56% right (below the hurdle), lose at adverse fills, and share one hero day.
  - **EN82.** The ADX ≥ 30 regime is worse on expiry (the inverse made more).
  - **EN73.** No forward forecast skill (MSE 1.004× the intercept's).
- **Post-score reporting fixes** (`post7.py`), labelled as such:
  - EN82's SENSEX gate routing defect (the verdict is unchanged, INCONCLUSIVE);
  - EN71's paired-side share per session (89.3%, as the audit found).
- **EN85.** Forward machine `fwd7.py`: an append-only ledger, the frozen code only, MISSING sessions named, a dry run and an idempotence receipt. It needs request 7's downloads.

**Data requests 8 and 9** (`2026-11-17-expiry-en/DATA_REQUESTS.md`): capture contracts for constituent quotes (EN74) and news receipt times (EN77). Both are the owner's decision; nothing is built.

**Verification:** check7.py PARITY_OK 24,180 arm-days / CAUSAL_OK 222 / MECH_OK / KNOWN_OK; score7.py selftest OK; fwd7.py dryrun IDEMPOTENT_OK (72 arm-days equal the score). Engine suite not run: no runtime source changed.

**State:**
- Dev research files and docs only, pushed to `codex/production-correction-hedge-p0`.
- No engine, configuration, `.env`, scheduler or Production change; Production checkout read at `55b5e942`.
- EN55's registration is unchanged.
- The score's background shell was reaped under memory pressure; the Python process completed on its own, so it was scored once.


## November 18 (night) - Round 6: EN56–EN70 scored once; no strategy passes; forward-test errata published before the first session (research only, Dev; nothing deployed; Production stays 55b5e942)

**Owner (Nov 18):** run the auditor's EN56–EN65 handoff (`docs/EXPIRY_RESEARCH_EN56_EN65.md`), enriched where useful, plus five slots of mine. "I am in no rush, but I need comprehensive thorough testing, which is correct in its nature."

**1. Errata before EN55's first forward session** (`e16bee2f`, `2026-11-18-expiry-en41/ERRATA-20261118.md`). The audit's findings were verified and agreed with.
- **Calendar:** the first sessions are SENSEX Nov 19 and NIFTY Nov 23 (Nov 24 is an NSE F&O holiday; dated recorder catalogue), not Nov 20/24.
- **Labels:** the 20-session result is relabelled COMPARISON.
- **New qualification layer:** first 40 expiries per index, ≥ 20 funded EN55 parents combined, fixed-cap net > 0 at ordinary and adverse, net without the best ≥ 0, no wallet halt. Power facts: 0.345 / 0.159 parents per expiry; about 1,000+ expiries to prove Rs 50 a session absolute.
- **Q28:** its proxies are relabelled (non-nested). The −2.1% / +17.6% is a same-clock markout from the initial bid.
- **EN49:** its candidate list read the next bar's fill and forced one lot. It abstained, so no trade changed.

**2. Round 6** (`docs/research/simulation/2026-11-18-expiry-en56/`): `PLAN6.md` frozen `7c58df23`; `en_score6.py` scored once; `ANATOMY6.md`.
- **Harness:** `run_day6` is a hooked copy of `run_day4`, proven equal on 15,600 arm-days, plus wallet and straddle parity. 627 causal checks.
- **Verdicts:** no strategy passes; all 18 Holm p = 1.0.
  - FAIL: EN60 CUSUM, EN61 HGB payoff model, EN62 option residual, EN63 liquid contract, EN64 price impact, EN67 EN55_ACTIVE (NIFTY; EN60 and EN67 on both indices).
  - INCONCLUSIVE: EN58 (one packet session), EN59 (the pair fits Rs 2,500 on 21/197 NIFTY, 0 SENSEX), EN65, and SENSEX for EN61–EN64.
- **Diagnostics:**
  - **EN56:** ≥ Rs 1,250 hindsight opportunity on 181/197 NIFTY afternoons, but every library cell loses on average (−60 to −190 a trade at Rs 2,500); direction right 49.5%.
  - **EN57:** EN55's wallet survival comes from the scout. EN55 is −3,036 with no resting fills and −9,590 with adversarial fills, so it is execution-unidentified. The wallet is path-dependent (+1 tick → +12,631; +1 bar → +23,957). Both books lose from Q4 2025.
  - **EN66:** a two-index wallet halts in May 2026.
  - **EN68:** P(halt within a year) EN55 1.4% NIFTY, 24% combined.
  - **EN69:** the put edge is the index move (+22,421), not volatility (−71).
  - **EN70:** recorder bars PARITY NOT ESTABLISHED (option closes 83.2% within Rs 0.10; Breeze has no NIFTY futures after Oct 28).
- **EN58 on real depth (Nov 17, 50 one-lot grid orders):** market orders −81 against resting bids −1,658. Passive fills fell 3.8% in 3 minutes (`post6-en58.json`, a post-score reporting fix, same frozen code).

**Data request 7** (`2026-11-17-expiry-en/DATA_REQUESTS.md`): Breeze index and front-future minutes for every expiry from Nov 19, which EN55's forward test needs.

**Verification:** en_lab6 checks PARITY_OK (15,600 arm-days), CAUSAL_OK (627), MECH_OK; en_score6.py selftest OK; score run once, exit 0 (start receipt results6-started.json); tr01.verify(): 802 chunks match. No python-engine source changed, so the engine suite was not rerun and the atlas not regenerated.

**State:**
- Dev research files and docs only, pushed to `codex/production-correction-hedge-p0`.
- No engine, configuration, `.env`, scheduler or Production change; Production checkout read at `55b5e942`.
- EN55's registration is unchanged.
- The EN55 forward-test mode (replay or live paper) is still deferred by the owner; round 6 shows only real resting orders can test its patient entry.

## November 18 (evening) - Round 5b: TR01 depth exported read-only; EN41/EN42 tested on real order-book packets; resting-bid fills measured (research only, Dev; nothing deployed; Production stays 55b5e942)

**Owner (Nov 18):** "If only data extraction is what you're doing, then sure go ahead. You can export the depth data from production and test it out."

**Export:** TR01 days 2026-11-16 and 2026-11-17 copied with `docker cp` from the Production `python-engine` container (read-only on the source) to `C:/Users/Urveesh/sentinel-operations/tr01-export-20261118`.
- All 802 chunks re-hashed against the recorder manifests; all match (10.2M and 10.5M packets, no disconnections).
- Nothing in Production changed.
- Nov 18 is still recording and is not an expiry, so it was not exported. BANKNIFTY is absent from the recording.

**Plan and score:** `docs/research/simulation/2026-11-18-expiry-en41/PLAN5B.md`, frozen `8737707a`; `en5b.py` scored once into `results5b.json`.

**Coverage:** the 80% one-second rule excludes Nov 16 (75.9%) and admits Nov 17 (81.5%, the only expiry session).

**Results:**
- **EN41:** 2 events in the day, both losing (−118 at 1 s delay, −147 at 10 s). INCONCLUSIVE by construction (one session).
- **EN42:** 0 events.
- **Order flow:** OFI on about one futures snapshot a second shows no continuation (+1.0 ticks at 30 s, t 0.77; −6.3 at 180 s).
- **Q28 resting bids:** 72% filled within 10 s and 89% within 60 s behind a median 349-lot queue. The minute-candle proxy agrees with the packets on 97.5% of orders. Fills are adversely selected: −2.1% a minute after a fill against +17.6% after a miss.

**Verification:** tr01.verify(): 802 chunks match the recorder manifests; en5b.py selftest OK; score run once, exit 0 (start receipt results5b-started.json). No python-engine source changed, so the engine suite was not rerun and the atlas not regenerated.

**State:**
- Dev research files and docs only, pushed to `codex/production-correction-hedge-p0`.
- The export folder lives outside the repo.
- No engine, configuration, `.env` or Production change.
- EN55 forward-test mode (replay or live paper) is deferred by the owner.

## November 18 (late) - EN41–EN55 scored once: none passes; the learned E03.2 (EN55) registered for a forward test (research only, Dev; nothing deployed; Production stays 55b5e942)

**Owner (Nov 18):** run the auditor's EN41–EN50 handoff (`docs/EXPIRY_RESEARCH_EN41_EN50.md`) plus five slots of mine, aiming for the most profit with the most loss control.
- Plan `docs/research/simulation/2026-11-18-expiry-en41/PLAN5.md`, frozen `4376ba80` before any score.
- Scored once by `en_score5.py` into `results5.json`, `anatomy5.json` and `results5-started.json`.
- Write-up `ANATOMY5.md`. Forward registration `FORWARD5.md`. Plain report `docs/EXPIRY_RESEARCH_EN.md`.

**Scope:** every held expiry afternoon is seen (NIFTY 197 sessions 2023 – Oct 2026, SENSEX 63), and no NIFTY 2020–22 expiry chains exist. This round is development screening only.

**Lab:** `en_lab5.py` builds on the immutable round-4 lab through four dispatchers that stay inert when off.
- results4 reproduced for 6 arms × 5 books × 3 fills.
- Synthetic checks for ridge, retention and straddles; 285 truncation-invariant decisions.
- Rs 30,000 wallets with 50% profit sweeps; brakes on the trading high-water, never reset.

**Results:**
- **DATA_UNAVAILABLE:** EN41/EN42 (no sealed depth packets; TR01 holds at most 2 expiries, unexported) and EN43 (no dated weights).
- **INCONCLUSIVE:**
  - EN48: one verified RBI decision on an expiry.
  - EN49: the ridge model's highest forecast 3-minute net was −4.1%; it abstained on all 13,699 rows.
  - EN50: changed 3 tickets.
- **FAIL:** EN44 (−4,298), EN45 (−10,898 NIFTY), EN46, EN47 (4 affordable responsive strikes), EN51 straddle bracket, EN52 (NIFTY +16,554 but −8,588 without its top 2 and −32,962 severe; SENSEX −8,351), EN53 at-the-money, EN54.
- **Tests:** Holm-adjusted p = 1.0 for all ten primaries.
- **EN55 (E03.2 + patient entry + scout + stall runner): FORWARD-ONLY.**
  - NIFTY fixed-cap +13,165 against E03.2's +14,275; severe +991 against −12,347.
  - Continuous Rs 30k wallet **+3,445, never halted**, against E03.2's −4,123, halted from Jan 18 2024. It came within Rs 387 of the halt.
  - Registered for the first 20 expiries per index after Nov 18.

**Capital:** the extra Rs 5,000 changes nothing for NIFTY (the brakes are rupee amounts). The sweep banked Rs 2,422 on SENSEX.

**Verification:** en_lab5.py check OK (dispatchers inert: results4 reproduced for E032/EN40/EN35_diag/EN32/EN28/EN36 x 5 books x 3 fills; RIDGE_OK RETENTION_OK STRADDLE_SYNTHETIC_OK; TRUNCATION_OK 285 decisions); en_score5.py selftest OK; score run once, exit 0 (start receipt results5-started.json). No python-engine source changed, so the engine suite was not rerun and the atlas not regenerated.

**State:**
- Dev research files and docs only, pushed to `codex/production-correction-hedge-p0`.
- No engine, configuration, `.env` or Production change; no migration. Nothing promoted, and tests are not profitable strategies.
- The auditor's EN41–EN50 doc and review folder stay untracked (theirs).
- **Owner's calls:**
  - whether to export TR01 depth for EN41/EN42;
  - whether EN55's forward test runs as replay or live paper (a GitHub-path implementation on the owner's word).

## November 18 - EN26–EN40 + the first fresh exam of E03.2 (NIFTY 2026, SENSEX): none passes, E03.2 unchanged (research only, Dev; nothing deployed; Production stays 55b5e942)

**Owner (Nov 18):** run the auditor's EN26–EN35 handoff (`docs/EXPIRY_RESEARCH_EN26_EN35.md`) plus five slots of mine, on today's Breeze download (NIFTY 2026 and SENSEX Jul 2025 – Nov 2026 expiry afternoons).
- Plan `docs/research/simulation/2026-11-17-expiry-en/PLAN4.md`, frozen `12f828d1` before any score. The hashes cover the transitive labs, loaders, fees and both data bindings.
- Scored once by `en_score4.py` into `results4.json`, `anatomy4.json` and `results4-started.json`.
- Write-up: `ANATOMY4.md`. Plain report: `docs/EXPIRY_RESEARCH_EN.md`.

**Data:**
- `en4_data.py` copies read-only into the sealed `_local/exam2026.sqlite`; the zip equals the database row for row.
- Untouched: NIFTY Jan 6 – Sep 8 2026 (36 days) and SENSEX Jul 29 2025 – Sep 3 2026 (58 days).
- Partly seen, reported apart: 7 NIFTY and 5 SENSEX days.
- Excluded: 6 days without Breeze index or futures, 2 days with thin SENSEX futures, and SENSEX before Jul 29 2025.

**Lab:** `en_lab4.py` adds the SENSEX spec (lot 20, BFO, 100-point steps, Rs 16.25–65).
- It reproduces E03.2, E03.1 and 8 frozen round-3 arms day by day.
- 528 contract picks equal the native picks.
- Synthetic checks cover EN26–EN29 and EN31.
- `rec2026b.py` repairs the auditor's quote-harness faults, with regression cases.

**E03.2 fails the family exam's test 7 on both fresh books.**
- **NIFTY 2026:** −3,847 on 9 tickets; random entries −961.
- **SENSEX:** +2,082, but −3,173 without its one +5,255 put.
- **Whole record:** across 248 expiry afternoons, two tickets made the +16,107 total; the other 74 lost −918.
- **Risk dial:** k = 1, no size passes.
- **Brakes:** a continuous book from Jan 2023 halts on Jan 18 2024; the brakes never reset.

**Slots:**
- **FAIL:** EN27, EN30, EN32, EN33, EN36, EN40, and the held EN21, EN25, EN14.
- **INCONCLUSIVE:** EN26, EN29, EN31, EN37, and the held EN12.
- **ONE-INDEX (pass on SENSEX only):** EN28, EN38, EN39.
- **NOT FEASIBLE:** EN34 (a next-week lot costs Rs 8,900–11,900 against a Rs 1,250/2,500 reserve).
- **NOT READY:** EN35.
- **Repairs:** EN16-R1 and EN18-R1 keep their FAIL verdicts.
- **Learned:**
  - Filters that remove losers also remove the rare hero (EN36, EN38, EN39).
  - Probing with half shrinks losers.
  - The stall runner keeps the hero's tail.
  - A resting bid saves about the spread.
  - At-the-money cuts range-trade losses by 20–99%.
  - NIFTY futures lead SENSEX by a minute (partial correlation 0.23), but the lead cannot be traded through options.

**Verification:** en4_data.py check OK (builder == exam2023 on 2024; export hash = binding); en_lab4.py check OK (run_day4 == E03.2, E03.1, 8 frozen round-3 arms day by day, 2023-25 x 3 fills; 528 choose4 == native; SYNTHETIC_OK EN26 EN27 EN28 EN29 EN31); rec2026b.py check OK; en_score4.py selftest OK; score run once, exit 0 (start receipt results4-started.json). No python-engine source changed, so the engine suite was not rerun and the atlas was not regenerated.

**State:**
- Dev only, research files and docs; pushed to `codex/production-correction-hedge-p0`.
- No engine, configuration, `.env` or Production change; no migration.
- Nothing promoted or deployed. Tests are not profitable strategies, and the paper book is not partner qualification.
- **Seen from now on:** NIFTY expiry afternoons Jan–Oct 2026 and SENSEX Jul 2025 – Oct 2026.
- **Still held:** EN15-R, EN16-R, EN11-R, NIFTY 2020–22, and TR01 depth for EN28 and EN26.
- **Owner's call:** whether E03.2 stays the paper main on NIFTY after failing this exam.

## November 18 - expiry data reminder: slots held open until the owner's data arrives (Dev docs only; nothing deployed)

The owner will arrange the missing data. The list, with priority, is `docs/research/simulation/2026-11-17-expiry-en/DATA_REQUESTS.md`:
1. NIFTY 2026 expiry afternoons (the E03.2 exam, plus EN21 / EN25 / EN14 / EN12);
2. SENSEX expiry afternoons, Oct 2024 – Nov 2026 (E03.2 has never been tested on SENSEX);
3. next-weekly near-ATM options on NIFTY expiry days 2023–26 (EN16-R);
4. NIFTY 50 constituents, 1-minute, from Kite (EN15-R);
5. 1-second data for E03.2's real strikes (EN11-R);
6. NIFTY 2020–22.

Breeze items go only through the breeze-history-download skill. When data lands, rerun the slot's frozen definition with a new freeze and score it once. No code change.

## November 18 (after midnight) - EN11–EN25 scored once: none passes, E03.2 unchanged (research only, Dev; nothing deployed; Production stays 55b5e942)

**Owner (Nov 17):** run the auditor's ten slots (`docs/EXPIRY_RESEARCH_EN11_EN20.md`) plus five of my own. Plan `docs/research/simulation/2026-11-17-expiry-en/PLAN3.md`, frozen `d2f53af7` before any score. Scored once by `en_score3.py` into `results3.json`, `anatomy3.json` and `results3-started.json`. The write-up with each slot's wins, losses, good and bad parts is `ANATOMY3.md`; the plain report is `docs/EXPIRY_RESEARCH_EN.md`.

- **Verdicts:** 13 FAIL. **EN12** (pay for the runner) and **EN20** (proven re-entry) are INCONCLUSIVE: one ticket moved each.
- **Exits held:**
  - EN11, the intrabar fast stop, is worse every year. 1-second data shows 16 of 42 stop touches recover within 60 s.
  - EN22, no hard stop, is roughly neutral.
  - EN12's diagnostic shows the runner pays only the 2024 hero (+8,903) and costs −4,104 over the other four 2x tickets.
- **Entries held:**
  - EN18: E03.2's nearest-OTM strike is the cheapest per rupee on real 2026 quotes.
  - EN20: E03.2's own retries after a stop are positive.
  - EN24, the futures-volume filter, removes the 2024 hero.
- **New setups each lose in their own book:**
  - EN13 range rotation;
  - EN14 second wave: it beats chasing the impulse by +7,707 over three years, but still fails;
  - EN17 burst pair;
  - EN19 late pin release;
  - EN23 last-half-hour momentum.
- **Signals:**
  - EN15: breadth adds no lead at 15 minutes.
  - EN16: the next-expiry check agrees 155 of 162 times, so it filters nothing.
- **Parts worth keeping (hypotheses only):**
  - EN21 scale-in halves wrong multi-lot puts;
  - EN25's resting bid is neutral in ordinary fills and much safer under severe ones.
- **Data now seen:**
  - forward-panel quotes, 19 expiry sessions Sep 10 – Nov 13 2026 (for these questions);
  - Kite 15-minute bars Jan–Jul 2026, for breadth;
  - NIFTY 1-second trades Jan–Mar 2026, for stop speed.
- **Verification:**
  - `en_lab3.py` CHECK_OK: hooks off = E03.2 day by day, 2023–25 × 3 fill levels;
  - the loader checks and `en_score3.py selftest` passed before the freeze.
  - Engine suite not re-run (no engine or source change in this round).
- **No impact:** no source, config, schema or `.env` change, and no download.
- **Next:**
  - forward paper tickets (0 of 20);
  - the owner's call on downloading SENSEX expiry afternoons and NIFTY 2026 chains through the skill;
  - measuring EN25's resting-bid fill rate on recorded quotes before any execution change.

## November 17 (late night) - EN07–EN10 and the release. The 2023 coverage re-score is identical; the volatility-regime gate, compression breakout and one-lot bank all fail with their lessons; E03.2 is unchanged. EN01 + EN02 + EN06 released to Production (DEPLOYED: Production 55b5e942, PR #142, verify_deployment exit 0)

**Owner (Nov 17):** five extra EN slots, each to improve the system or teach something. The auditor's brief is `docs/EXPIRY_RESEARCH_EN06_EN15.md`. Plan `docs/research/simulation/2026-11-17-expiry-en/PLAN2.md`, frozen `2b586f36`. Results in `README.md` there and in `docs/EXPIRY_RESEARCH_EN.md`.

- **EN07** (`exam2023b.py`, freeze `9624b542`): the 2023 exam re-scored once with the coverage rule as written. The check now requires strikes at the decision minute, keeps per-arm/side counts and draws the random control from the matched available pool.
  - Every arm is identical to the paisa. The same 2 Jan 25 decisions are unavailable, and all seven verdicts are unchanged.
  - E03.1 is below 37 of 40 matched random books.
  - So the 2023 failure (E03.2 −3,645) is real.
- **EN08:** the calm-morning gate (no entry below the pooled lower tercile of the 09:15–13:00 range, 0.519%) **fails**.
  - It helps 2023 (−1,776) and 2024 (+15,872) but cuts 2025 to +2,399. 2025's calm-day tickets won 5 of 5 (+3,538), while 2023's lost 9 (−1,869).
  - The 13:00 straddle tiers split just as inconsistently.
  - No stable regime explains E03.2's edge.
- **EN09:** the compression-to-breakout setup **fails**.
  - Alone it made −2,920 / −4,200 / −4,197 (2023/24/25), below its matched random-side null every year (−2,293 / −3,281 / −3,900).
  - Added to E03.2 it took 32 tickets with 5 winners.
  - Expiry-afternoon breakouts are false breaks.
- **EN10:** the one-lot bank at one initial-risk unit **fails**. It changed 6 tickets in 3 years, with mixed results.

**State:**
- NIFTY 2023 expiry chains are now seen; no unseen full-chain expiry data is left.
- Next:
  - downloads of NIFTY 2026 and SENSEX expiry afternoons (skill only);
  - forward paper tickets (E03.2 has 0 of 20).

**Release:**
- PR #142, `codex/release-20261117-en`: `evolve/smart-strategies` + hedge-p0. Doc-only conflicts with #141 were resolved keeping both sides, and the atlas was regenerated.
- Merged-tree suites:
  - before EN06: 6,468 passed, 4 skipped, exit 0;
  - with EN06: 6,476 passed, 4 skipped, exit 0.

**Deploy (Nov 17, ~22:30 IST, owner: "Yes, PR + deploy here"):**
- Docker Desktop had stopped; it was started, and Production came back on `0b645d77`.
- PR #142 merged as `55b5e942` (second parent `041f7db1` = reviewed head).
- Rollback images are tagged `production_trading-sentinel-{python-engine,node-gateway,agent}:rollback-0b645d7`.
- The build was stamped `55b5e942` / 2026-11-17T16:55:28Z (`release-receipts/build-env-55b5e942….txt`), then built one service at a time, recreated, and nginx restarted.
- `verify_deployment.py` exit 0, receipt `release-receipts/55b5e942….json`.
- The live engine shows:
  - main E032, E032 on, paper NIFTY,SENSEX;
  - TICK_START 12:47, 1,038 slots;
  - last_flat on Dec 8 15:28, fill_model at 15:20 on Dec 8 CONTINUOUS;
  - the EN06 functions present;
  - the E03.2 book flat with 0 positions.
- No startup errors. No backup was taken (owner's standing rule: no stored-data change, additive table only).

**Anatomy (owner's rule, Nov 17):** `ANATOMY.md` / `anatomy.py` record where every EN arm and E03.2 won and lost, asserted against the scored totals.
- E03.2's stop exits cost −6,885 over 2023–25; its 8-minute clock exit and its 14:00–14:30 entries are positive every year.
- EN03's losses tripped the brake and removed +5,905 of later winners.
- EN09 crowded out the 2024 hero (−11,302).

**Rollback caution:** once E03.2 holds a SETTLED_ASSUMED or UNRESOLVED ticket, pre-EN01 code fails its cash journal. Roll back only to EN01+ code, or repair that row first.

## November 17 (late night) - EN06: the paper execution contract (auditor's brief `docs/EXPIRY_RESEARCH_EN06_EN15.md`), and the NIFTY 2023 E03-family exam scored once on the owner's word. Every arm loses: E03.2 −3,645 ordinary on 17 tickets, and puts are no better than calls. E03.2 stays paper only with no size step (Dev; release PR #142)

**NIFTY 2023 exam:**
- The owner's word is "Yes, open 2023 now", recorded in `docs/research/simulation/2026-11-17-expiry-en/OWNER_WORD.md`. Freeze `af484542`, results `33425393` (`exam2023-results.json`).
- It covered 49 of 52 expiries. Jan 5, 12 and 19 have no option rows and count as unavailable.

| Arm | Ordinary | Adverse |
|---|---:|---:|
| E02 | −2,416 | −2,764 |
| E03 | −3,222 | −3,167 |
| E03.1 | −3,132 | −3,076 |
| E03.2 | −3,645 | −4,036 |
| 3x puts | −4,215 | −4,319 |

- E03.2 had 17 tickets and 3 winning days. Every arm lost in every quarter.
- E03.1 did worse than 39 of 40 random-entry books.
- The put asymmetry failed: per ticket, puts −212 and calls −165.
- The auditor found the coverage check too loose: it tested strike membership over the whole day, not at
  the decision minute, and the random pool was not matched to available decisions. A corrected re-score is
  EN07 (disclosed; the rules stay unchanged).

**EN06 (engine, Dev):**
- `expiry_e02.usable` / `consume` / `state['consumed']`: the depth a paper sale took is saved with the fill.
  Neither a repeated callback on the same archived packet nor a newer packet with identical bids sells it
  again. These are counted apart as `exit.same_packet` / `exit.unchanged_depth`.
- `summary_lines` shows filled net (partial sales of settled tickets included), the assumed residual (not a
  fill) and open tickets apart.
- Notices are stored with the fill in `e02_notices` (`keep_notices` for the main ticket) and drained to the
  outbox by key (`drain_notices`).
- The hourly job reconciles E02-family legs BEFORE the expiry book queues its day summary.
- `fill_model(clock, day)`: AUCTION_WINDOW from 15:15 under CAS phase 1, from 15:30 under CAS 2.0.
  `_settlement_spot` returns None from 2026-12-07, so a leg left open is UNRESOLVED at its worst case; the
  constituent-VWAP official settlement is not wired in. BSE is treated the same (conservative, unverified).

**Tests:**
- `tests/test_expiry_en06.py`, 8 tests. 6 fail on the EN01 engine. The other 2 are a 13:00 route fixture:
  recorder ticks from 12:47 → signal → plan → fill at 13:00, and a late login and a missing minute refuse.
- `-k "expiry or scheduler"`: 344 passed. The merged release tree before EN06: 6,468 passed, 4 skipped,
  exit 0.

**Rollback caution:** once E03.2 holds a SETTLED_ASSUMED or UNRESOLVED ticket, pre-EN01 code fails its cash
journal check (it totals CLOSED only). Roll back only to EN01+ code, or repair that ticket's row first.

## November 17 (night) - EN01–EN05: E03.2 improvements per the Nov 17 audit. Honest expiry exits (EN01) and a 12:47 recording start, so live E03.2 decides from 13:00 like its lab (EN02), in Dev. The put gate, put size and put runner arms (EN03–EN05) fail their frozen rules, so E03.2 is unchanged and 3x puts become an arm of the prepared NIFTY 2023 exam (Dev only, not deployed)

**Owner (Nov 17):**
- Five SN-style slots, EN01 to EN05, each an improvement on the E03.2 baseline, tested on our data.
- Audit of Production `0b645d77`: E03.2 opened 0 paper tickets in 4 live sessions (Nov 5, 9, 12, 17); its
  efficiency gate gave 404 of 480 refusals. It also found two exit defects and a Dec 7 close question.
- Plan frozen `08bc55b8`. Results: `docs/research/simulation/2026-11-17-expiry-en/README.md`. Plain
  report: `docs/EXPIRY_RESEARCH_EN.md`.

**EN01 (engine, Dev): honest exits.**
- `expiry_e02.run_tick` makes one exit attempt per quote snapshot. FLAT_TIME waits a snapshot when a sale
  or a latched exit already used this tick's bids; the old code could sell one displayed lot twice at
  15:14.
- Every sale is returned as a notice (the old code kept only the last).
- A leg still open after its session is settled instead of returning `UNRESOLVED_PRIOR_DAY` on every
  later tick (`settle()`, `booked()`, `SETTLED`):
  - SETTLED_ASSUMED at intrinsic, less exercise STT, from our sampled post-auction index (before CAS 2.0);
  - otherwise UNRESOLVED at its worst case;
  - the value goes in `assumed_pnl` and is never a fill.
- The cash journal, `day_results` and `summary_lines` include assumed values.
- `expiry_e02.reconcile(db_path, variant, now)` settles a stuck leg the same evening. The hourly
  `_run_expiry_paper_reconcile_safe` calls it for every variant and queues the main ticket's notice.
- `expiry_paper.can_fill` / `last_flat` / `expiring_close` (via `market_calendar.expiring_index_close_time`):
  - no paper fill at or after the expiring contracts' close (15:40, or 15:30 from 2026-12-07);
  - every flat time capped two minutes before it, so A/B/C's FINAL_FLAT 15:38 becomes 15:28 from Dec 7;
  - before Dec 7 nothing changes.
- The settlement source for A/B/C from Dec 7 (official VWAP 15:00–15:30 against our sampled index) is
  still open.

**EN02 (engine, Dev): the 13:00 warm-up.**
- `expiry_paper.TICK_START` is 12:47 (it was 12:59); `EXPECTED_SLOTS` is 1,038 (it was 966).
- E03.2's signal needs 12 one-minute bars, so live it could not decide before about 13:11. The lab trades
  from 13:00; 2 of its 39 tickets (+Rs 1,715) were decided at 13:00–13:10.
- A, B and C act only inside their own 13:00+ windows.
- Rollback: `TICK_START` 12:59.

**EN03–EN05 (lab, in-sample NIFTY 2024 + 2025; `en_lab.py` reproduces E03.2 +21,517.55 day by day):**

| Arm | Ordinary | Adverse | Severe | Verdict |
|---|---:|---:|---:|---|
| E03.2 (control) | +21,518 | +20,001 | −2,438 | — |
| EN03 put gate 0.65 | +10,367 | +7,367 | −4,070 | Fails all checks |
| EN04 puts 3x | +34,165 | +31,341 | −3,277 | Passes alone and passes `RISK_PLAN.md`. Neighbours fail: 2.5x on 2024 net without the best day (lot rounding); 3.5x on severe −4,232. Not adopted. |
| EN05 put runner 1.2 | +18,351 | +17,166 | −3,046 | Both years lower; fails |

- EN03's added put tickets lose in both years. At 0.60: 2024 had 16 tickets, 4 winners, −4,183; 2025 had
  14 tickets, 3 winners, −7,221. The edge exists only in the strongest trends.
- No candidate: E03.2 is unchanged.

**Other checks and the 2023 exam:**
- **SENSEX calibration (descriptive, on the forward-panel quote archive):** in-band strikes exist on
  83–100% of 13:00–15:00 minutes, except puts on Sep 10 and Oct 1. No bug.
- **Engine replay** on the 9 Production recordings with 5-level packets: identical to the Nov 5 receipt
  (2 tickets, −822.96).
- **Data census (row counts only):** the Breeze database has same-day-expiry afternoon option rows only
  for NIFTY 2023 (protected), 2024 and 2025. NIFTY 2019–22, NIFTY 2026 and SENSEX 2024–26 have none.
- **Exam:** `EXAM_EN_ADDENDUM.md` + `exam2023.py` add E03.2-stands (test 7) and 3x puts with neighbours
  (test 8) to the frozen E03-family exam. The route is NIFTY 2023 from the sealed export.
  `exam2023.py check` proves the loader against `data.load_year` on 2024.
- **Scoring needs the owner's word** (`OWNER_WORD.md`, then `freeze`, commit, `score` once).

**Next:**
1. The owner's word on NIFTY 2023.
2. A download, through the breeze-history-download skill only, of expiry-afternoon chains: NIFTY 2026,
   SENSEX Oct 2024 – Nov 2026, NIFTY 2020–22.
3. E03.2 forward tickets: 0 of 20.

**Verification:**
- `tests/test_expiry_en01.py` 8 passed; 6 of its first 7 fail on the old code.
- `-k expiry` 231 passed; `test_expiry_en01` + `test_expiry_paper` 71 passed after EN02.
- Full engine suite: 6,465 passed, 4 skipped, exit 0 (11 min 36 s). Commits: plan `08bc55b8`, implementation + results `0604fae0`.
- Atlas regenerated.

**State:** no `.env` or schema change; Dev only, not pushed or deployed until the owner says so. Docker
Desktop was not running at 20:55 IST on Nov 17, so Production was down; it was not started from here.

## November 17 (night) - SN476–SN490: Gold v5 unchanged loses on its never-run 2020–21 sample (−₹64,783 @205 from ₹30k), so Gold has lost in four of seven years and earned only in 2024–26; the live engine can take every trade the benchmark credits and matches its rules to the paisa; no challenger survives (failed-add exit, faster entry, expert adds, oil / rupee filter, next-week option, ETF trend); held-contract research pin in Dev (research only, nothing deployed)

**Owner (Nov 17):** the auditor's ten Gold slots (`docs/research/fno/2026-11-17-sn476/BRIEF.md`, byte-exact copy of `2026-11-17-gold-v5-next-ten/HANDOFF.md`) plus five own. Plan `bf895633` (amendments A1–A4). Results: `docs/research/fno/2026-11-17-sn476/README.md`.

- **SN482 (2020–21, route of SN366: `sn482_build.py` / `sn482_exam.py` / `n08_shim2.py`, n08_lab.py untouched):** Gold v5 unchanged on NIFTY Jan 2020 – Aug 2021: ₹30k −64,783 @205 / −93,971 @400 (5 of 20 months positive, refills 1,36,305); one lot −35,767 / −52,884. Over 2020–26 the ₹30k book averages ₹612 a replay session @205 (₹300 @400), one lot ₹84 / ₹11.
- **SN476:** Gold started Nov 13 with 0 eligible decisions (no NIFTY N11 signal Nov 13/16, Nov 17 expiry-day refusal); the paper record gated at 0.85 holds all 186 benchmark trades (+~2 a year more); lots, contract, charges and net match the replay to the paisa. Divergences (owner's call): the runtime stop omits the ₹205 reserve, growth/refill use unstressed nets, stops are sampled once a minute (worst day ~₹1,100 a lot worse), adds/trail use the future (replay: the index).
- **SN477 (Dev, not deployed):** `python-engine/research_pins.py` pins each SN Gold entry's and N11 paper record's exact contract in the research collector's selected-leg store until 15:20 (`RESEARCH_PIN_PAPER_LEGS`, default on); SN464's two unpriced deep-ITM winners stay quoted; the tick recorder needed no change. Tests: `tests/test_research_pins.py` (9) + Gold / N11 / leg store / collector / recorder suites = 99 pass; full engine suite 6,458 passed, 4 skipped (exit 0; a first run stopped on a timing-sensitive kite_client rate-limiter test while other jobs ran, which then passed 3 of 3 alone). Atlas regenerated.
- **Fails:** SN480 failed-add sale (2023–26 −1,56,875 @205; dipped adds recover), SN486 its neighbours, SN478 one-minute-faster entry, SN489 expert-specific adds, SN483 oil + rupee add filter, SN484 NIFTYBEES trend (CAGR 1.7% vs buy-and-hold 10.7% over 2020–26); SN481 next-week option INSUFFICIENT (no data; 5 archive pairs all favour the front contract); SN490 no survivor on 2020–21.
- **Learned:** Gold's money is 79% first lots, mostly puts and TPB (SN487); without deposits ₹30k at ₹400 is bust by Dec 2023 (SN480b); a packet-triggered stop-limit recovers ~₹140–160 a lot per stop on the same touch (SN479, mechanism on Nov 16–17 packets).
- **Forward:** SN485 / `fw10.py` - Gold v5 alone from 2026-11-18 for 585 market sessions (~2.4 years), scored once on read-only Production receipts.
- **Release state:** Dev only (branch `codex/production-correction-hedge-p0`, not pushed). Production `0b645d77` only read (throwaway read-only container). No config migration; one new setting `RESEARCH_PIN_PAPER_LEGS` (default True) takes effect only on deploy.

## November 17, 2026 - Ten follow-up F&O slots verified

- [Ten-slot report and reproducibility trail](research/fno/2026-11-17-ten-slots/README.md), frozen at `ddf21285`, serialization correction and scored source `4acf76ba`.
- Offline run completed. Clock and cash checks passed, 76 ledger parity checks and 2,050 modeled fill records reconciled. Gold's control replay matched.
- No admission, configuration change, migration, push or deployment. The 2023 expiry-chain exam was excluded.

## November 17 (evening) - SN456–SN475: prior-session FII positioning adds nothing to a 10:00 NIFTY forecast (Clark–West p 0.62) and the popular FII long-ratio rule is wrong-signed; Kronos-small zero-shot forecasts the next half hour worse than no change (MAE 37.8 against 13.2 bp); none of Gold's six-lot exits lacked bids (the gaps were recording gaps, including deep-ITM winners outside the archive's strike window); Gold leaves 77.5% of sessions clear at 10:00, so the gap is skill, not capacity: break-even needs a forecast correlated ~0.2 with the next hour; our forward verdicts mostly cannot tell an edge from none (only fx5 is informative); BANKNIFTY F1 cannot reach its verdict (research only, nothing deployed)

**Owner (Nov 17):** the auditor's SN456–SN470 (`docs/SN456_SN470_AI_RESEARCH_BRIEF.md`, `6f6d9d0f`) plus five own slots. Plan `83e1b444`. Results: `docs/research/fno/2026-11-17-sn456/README.md`.

**Findings:**
- **Positioning (SN456 / SN473 / SN471):**
  - 1,508 out-of-sample days: Clark–West −1.34 (p 0.62), permutation p 0.82.
  - No horizon shows the information (correlations with gap / open / 10–11 / afternoon all within ±0.03).
  - The contrarian FII long-ratio rule is wrong-signed.
  - On Gold's own trades: agreeing trades earn more in 2023–26 but the sign flips in 2022 (fails; post-hoc hypothesis only).
- **Kronos (SN458):** Kronos-small zero-shot forecasts the next half hour worse than no change (MAE 37.8 against 13.2 bp).
- **Gold's exits (SN464 / SN474):**
  - 0 observed ZERO_BID / PARTIAL; 2 feed stops; 2 deep-ITM winners outside the 11-strike window.
  - 15:10 books hold 6 lots 100% of the time.
  - 15:05 looked better (+8%) but the clock curve zig-zags (sensitivity only).
- **Capacity and skill (SN461 / SN475 / SN462):**
  - Gold is clear at 10:00 on 98.8% of replay days.
  - Break-even needs a correlation of 0.215 (0.104 on the top 30%).
  - SN456's forecasts were uncalibrated (₹10.5 a session at ₹205).
- **Verdict power (SN469 / SN472):**
  - A wage-level edge clears zero in 10% of 60-session tests.
  - fw9a passes a zero-edge book 19.8% of the time and its own claim 36.9%; SN300a / F1 barely pass at all.
  - fx5 is informative (93% at ₹154 a decision).
- **Plumbing:**
  - BANKNIFTY F1 needs about 4 years for 30 triggers (SN467).
  - `wallet_sm.py` + 8 fixtures (SN468).
  - Exit depth INSUFFICIENT (SN460).
  - The duplicate screen finds 71% (SN463).
  - The filing parser works on NSE's rendered view (SN457).
  - FII cash BLOCKED (SN466).

**Runtime:** no change. Still awaiting "deploy": SN329 hours, the V8 shadow, the recorder's BANKNIFTY chains (`1bfed1d0`). The protected 2023 expiry exam is unspent.


## November 17 (afternoon) - SN441–SN455: on Gold's empty days a one-hour ITM trade needs ~62% / 77% direction (₹205 / ₹400); timing headroom (~₹1,000 a decision in hindsight) cannot be captured by waits, discounts or resting bids, and Gold's entries must stay immediate; Gold's replay is future-blind and ₹205 covers its cost at 6 lots; bank results, the London clock and expiry-afternoon pinning give nothing usable; expiry momentum is real-looking but does not pay; a development number has predicted almost nothing (median unseen / development −0.22) (research only, nothing deployed)

**Owner (Nov 17):** the auditor's SN441–SN450 (`docs/SN441_SN450_RESEARCH_BRIEF.md` + `docs/research/fno/2026-11-17-sn441/nse-bank-filings-pilot.csv`, `6141c1df`) plus five own slots. Plan `f56f5807`. Results: `docs/research/fno/2026-11-17-sn441/README.md`.

**Findings:**
- **Direction hurdle (SN441):** on 98 common two-sided cells, break-even is 57.6% / 66.5%; on Gold-empty days 61.8% / 77.2%.
- **Timing (SN442 / SN443 / SN453 / SN454):** the hindsight forward best price is worth ~₹1,000 a decision, but every observable patient entry loses. In Gold: delays −3 to −12%, a limit −74%.
- **Gold's integrity and cost (SN452 / SN445):** all 186 decisions are identical with the future removed. Real depth at 6 lots costs +₹120 a lot over the model, inside ₹205.
- **Information clocks (SN447 / SN448 / SN451):**
  - bank results are INSUFFICIENT (8 sessions);
  - there is no London clock;
  - there is no expiry pin;
  - expiry-afternoon momentum hits 57.7% against a 43.8% placebo, but makes +₹88 / −₹94 a trade.
- **Loss bound (SN446):** a cheaper-strike ladder trades 39 times for ₹18k in four years.
- **Program record (SN455):** 5 of 19 frozen development / unseen pairs kept their sign; only WK-H kept its rate.
- **Baseline (SN450):** Gold 2023–26 at ₹205 makes ₹901 a market session, ₹750+ on 6.2% of sessions, its best 5 days are 41% of profit, and its longest stretch without a new high is 226 sessions.
- **New frozen forward companion:** `fx5.py` (SN444; read once at 60 decisions).

**Runtime:** no change. Still awaiting "deploy": SN329 hours, the V8 shadow, and the recorder's BANKNIFTY chains (`1bfed1d0`). The protected 2023 expiry exam is unspent (the owner's call).

## November 17 (midday) - SN426–SN440: the hindsight money is mostly timing and direction (break-even needs ~56% / ~68% direction at ₹205 / ₹400); Gold's expiry mornings hold ~7 signals a year (insufficient); Gold's exit headroom exists, but every exit rule cuts its winners; ₹205 is the realistic cost (Gold ≈ ₹617 a real session); a hard loss bound stops Gold at ₹30k (research only, nothing deployed)

**Owner (Nov 17):** the auditor's SN426–SN435 (`docs/SN426_SN435_RESEARCH_BRIEF.md`) plus five own slots. Plan `123301ac`. Results: `docs/research/fno/2026-11-17-sn426/README.md`.

**Findings:**
- **Dates and signals (SN426):** of 1,195 sessions Gold's replay holds 932; 251 are expiries, 4 special and 8 data holes. Gold skips 66 signals because it already holds a position.
- **Expiry mornings (SN427):** a hooked N11 rerun (parity with every saved evaluation) finds a morning candidate on 27 of ~200 expiry days; the 5 priced cases lose; insufficient.
- **The hindsight money (SN428):** per decision, perfect side +₹1,269, perfect exit +₹1,240, perfect entry minute +₹2,126 (₹205).
- **Exits (SN429 / SN439 / SN439b):** Gold leaves ₹2,085 a lot of exit headroom, but fixed checkpoints, no-progress cuts and breakeven locks all lose more than they save.
- **Loss bound (SN434):** a full-loss bound leaves Gold 4 trades in four years; the current trigger stop keeps up to ₹1 lakh at risk.
- **Feed, size, edge map (SN436–SN438):** no extra panel book, size-by-expert rule or time cutoff improves both 2022 and 2023–26.
- **Real cost (SN440):** paper fills cost a median ₹6.5 a lot (mean ₹59) more than the model, so ₹205 stress is conservative.
- **Blocked:** SN430 (NSE refused automated access), SN431 (recorder not deployed).
- **Plumbing (SN432):** 5-second ask confirmation filled better on one morning; plumbing only.

**Runtime:** no change. Still awaiting "deploy": SN329, V8 shadow, the recorder's BANKNIFTY chains (`1bfed1d0`).

## November 17 (late morning) - SN411–SN425: every day offered ₹750 (hindsight), so the gap is selection; Gold takes every signal but its replay excludes expiry days (₹617 a real session at ₹205, not ₹791); Gold's signal settings are flat and its exposure settings are leverage; BANKNIFTY is the only other venue, mostly in its last week; recorder change for BANKNIFTY in Dev (NOT deployed)

**Owner (Nov 17):** the auditor's SN411–SN420 (`docs/SN411_SN420_RESEARCH_BRIEF.md`) plus five own slots. Plan `e5cc95b7`. Results: `docs/research/fno/2026-11-17-sn411/README.md`.

**Code (Dev only, `1bfed1d0`, awaiting the owner's "deploy"):**
- **What it does:** `tick_recorder.py` records research chains for `TICK_RECORDER_EXTRA_UNDERLYINGS` (default BANKNIFTY): futures plus options on `TICK_RECORDER_EXTRA_EXPIRIES` = 2 expiries, `TICK_RECORDER_EXTRA_STRIKES` = 10 strikes either side. NIFTY / SENSEX keep their own limits.
- **Scope:** only names with an `fno_underlyings` book are recorded (FINNIFTY is skipped).
- **Budget:** about +15% bytes, against the 600 MiB day cap.
- **Off switch:** `TICK_RECORDER_EXTRA_UNDERLYINGS=""`.
- **Tests:** 2 new; `test_tick_recorder` 15 passed. Atlas regenerated.

**Findings:**
- **Hindsight ceiling (SN412):** one affordable lot offered a median ₹9,376 a day on all 42 real-quote days; 83–97% of fixed-clock windows held ₹750.
- **Gold:**
  - **Coverage (SN422):** its replay holds 932 of 1,195 sessions (no NIFTY expiry days); 730 have no signal; 0 signals go untaken.
  - **Parameters (SN421):** the extension is flat; scale-in, ITM, day room, lots and growth each move the result 24–37%.
  - **Size ladder (SN424):** 1 lot ₹2.14 lakh, deployed ₹8.51 lakh, cap 5 ₹15.5 lakh (2023–26), with the worst month scaling to −₹84k.
  - **Tail (SN425):** 2 days lost more than 20% of the wallet; a no-bid exit could cost a full ₹1 lakh debit.
  - **Stand-aside (SN418):** fires only in 2022–23; mildly positive at one lot; retained.
  - **Live clock (SN411 B):** entries arrive 44–53 s after the bar end against the replay's 59 s.
- **Other indices (SN413 A, public NSE end-of-day files):** BANKNIFTY front ATM is affordable on 30% of sessions (93% in its last week); FINNIFTY is equally affordable but thin (314 trades a day).
- **The bank-sector residual (SN414):** it does not persist (−4.4 bp at 45 min); it reverses at 15–30 min in all 27 grid cells (post hoc).
- **The one-ledger opener (SN419):** +₹22.8k / +₹12.2k over 10 months; all 12 of its stops slipped.
- **Closed:** company results (SN415) and USDINR (SN416) at feasibility; SN417's partner protocol is frozen, not run.

**Forward:**
- fw7c / fw9b frozen (25 tests) beside fw7a / fw7b and fw9 / fw9a;
- F1 (BANKNIFTY residual fade, `F1_SN420_SPEC.md`) is pre-registered for recorder data after the deploy.

**Runtime:** no change. Still awaiting "deploy": SN329, V8 shadow, and now the recorder's BANKNIFTY chains.

## November 17 (morning) - SN396–SN410: on the real 09:16:00 clock the opening trade loses (the +₹46 was a one-minute label lead); "cheap" sorts mornings but fails its search-corrected and pre-auction checks; N10 vs N11 inside Gold = the stand-aside alone; Gold is not a clock artefact; forward companions fw7b / fw9a / fw8a frozen (research only, nothing deployed)

**Owner (Nov 17):** the auditor's SN396–SN405 (`docs/SN396_SN405_RESEARCH_BRIEF.md`) plus five own slots. Plan `00693405`. Results: `docs/research/fno/2026-11-17-sn396/README.md`.

**Opening trade:**
- **The real clock (SN396).** gl labels a bar by its start and trades its close, so SN382's "09:16" was a 09:17:00 decision. On the HONEST clock (09:15 close = 09:16:00) the trade makes −₹81 / −₹235 a session (₹205 / ₹400). With 59 s of latency and a capped order it makes −₹253, because the cap fills mostly when the price falls.
- **CHEAP survives the clock:** +₹335 / +₹182 a cheap session.
- **But "cheap" is not proven:**
  - it is mostly a direction effect, tangled with the calendar, and the continuous jump has no slope (SN397);
  - the White reality check over the 24-rule family gives p 0.80 (studentized 0.90);
  - the 720-cell map has no positive cell without the filter, and a stricter cut does worse (SN406);
  - on 2022–2025 gap days it gives +₹19 / −₹147 (SN407).
- **No affordable option breaks even on the opening move:** the hurdle is about 13 points against a forecast of 1.3 (SN399).
- **Since Sep 7** the move is spent before 09:16:00 (SN410).

**Gold:**
- **SN403:** in 2022 the N10–N11 gap is entirely the stand-aside (N10's retry never fired). Over five years the stand-aside's blocked trades net −₹822; its in-sample lead is a compounding path effect. DEPLOYED still leads 2022–26.
- **SN404 / SN408:** option richness at entry predicts nothing.
- **SN409:** one minute of latency costs 7.7% (₹8.51L → ₹7.86L); Gold is intact.
- **SN405:** ₹791 a session at ₹205, ₹409 at ₹400; Gold trades on 17% of sessions.

**Coverage, all closed:**
- roll days (the next-week lot affordable on 3 of 7);
- SENSEX on NIFTY's skip days (−₹547 a session on NIFTY expiry days);
- RBI days (3 events, all stopped);
- Kite flow can't be trade-signed (about 198 trades per packet).

**Forward queue:**
- fw7a / fw7b / fw7 / fw5 together after SN300a;
- fw9 + fw9a at 15 cheap fills or 60 sessions;
- fw8 + fw8a at 20 sessions;
- fw6 from Dec 7.
NSE's 2027 holiday list must go into `fw9a.HOLIDAYS` before any 2027 session is scored.

**Runtime:** no change. Still awaiting "deploy": SN329, V8 shadow.

## November 16 (late night) - SN381–SN395: the opening trade made honest (fragile; the ITM-vs-ATM edge is the robust part), Gold's 2022 exam closed (N10 sheet D yes; N10 retry is the sheets' lead), the wage needs capital; forward scorers fw7a / fw8 / fw9 frozen (research only, nothing deployed)

**Owner (Nov 16):** the auditor's SN381–SN390 (`docs/SN381_SN390_RESEARCH_BRIEF.md`) plus five own slots. Plan `c6e99cee`. Results: `docs/research/fno/2026-11-16-sn381/README.md`.

**The auditor's three flaws** (one-strike fallback over the cash room, a fallback signal that could arrive after 09:16, controls compared on a different subset) are confirmed and fixed in `sn381/fw7a.py`, with 9 synthetic tests. fw5 / fw7 are kept as frozen.

**Opening trade:**
- **Under honest rules** it is +₹46 a session at ₹205 (−₹7 without the best day, −₹137 at ₹400), and −₹447 after NSE's Sep 7 auction change (SN382).
- **The robust part is the expression:** ITM beats ATM by +₹122 a trade on the same days, mostly from a larger delta (SN382 / SN383).
- **The only promising split is cheap overnight opens** (+₹396 / +₹199 per session, 73 sessions, permutation p 0.031, the best of ~10 splits), frozen forward as `sn381/fw9.py` (SN394).
- **Closed:** the 09:36 exit, cash agreement (coverage), auction size, indicative drift (too few).

**Gold:**
- **SN387, N10 sheet D yes:** one account 2022–26, N10 with WATCH ₹4,41,853 against CUSHION ₹4,15,120. N10's sheet passes A–D and N11's fails A and B.
- **SN392, Gold v5 on 2022:** −₹15,281 with N11 signals against +₹4,681 with N10 / NO_STAND. Over 2022–26 the deployed signals still lead, on in-sample years. No change.

**Wage (SN389 / SN395):**
- From ₹30k + ₹30k, profit-only pays about ₹525 a session on a 2022-type start, with up to a 21-month dry spell.
- A fixed ₹750 a session needs ₹2–5 lakh of outside money in the first years.

**Forward queue (after SN300a):** fw5 / fw7 / fw7a (20 sessions), fw9 (15 cheap fills or 60 sessions), fw8 (signed flow, 20 sessions), fw6 (from Dec 7, needs the recorder to 15:46).

**Runtime:** no change. Still awaiting "deploy": SN329, V8 shadow.

## November 16 (night) - SN366–SN380: Gold's unseen 2022 exam run (Gold v5 −₹15,281 from ₹30k, same profile as 2023); the opening direction is a 20–30-minute effect; chain pressure sensors are too small for a bought option; forward fw7 frozen (research only, nothing deployed)

**Owner (Nov 16):** the auditor's SN366–SN375 (`docs/SN366_SN375_RESEARCH_BRIEF.md`) plus five own slots. Plan `3740b461`, amendments B1–B4. Results: `docs/research/fno/2026-11-16-sn366/README.md`.

**SN366 (Gold / N11 on unseen 2022):**
- **Gates:** wiring W (TEST2025 trade for trade) and evidence W2 (with a negative control) passed; 2022 data built from this PC.
- **First opening:** a wiring fault. N09's volatility reading used fixed daily files with a 21-month hole. It was corrected (`SOURCE_CORRECTION_2022.md`, both receipts kept) and replayed once more.
- **Nets:** N10 retry −₹3,803, N08 −₹6,874, N11 −₹14,079; random-entry median −₹76,062.
- **N11 sheet:** A no, B no (the stand-aside cost ₹5,449).
- **N10 sheet:** A–C yes; D not run.
- **Gold v5 from ₹30k:** −₹15,281 at ₹205, 4 of 12 months positive, ₹53,896 refilled. Like 2023 (−₹12,107).
- **`n08_lab.py`** is unchanged; the 2022 points live in `sn366/n08_shim.py`.

**Gap-day ideas:**
- **The opening direction is gone at 10:15** (SN371). An ITM leg keeps ₹55–110 more of it at 09:16 (SN376: +₹67 at ₹205 on 171 auction sessions, 2026 only).
- **Opening richness scales with the overnight IV jump** (SN377).
- **Closed or blocked:**
  - wings (SN368: the two-tenor test is not computable on the archive; the front tenor points the other way);
  - synthetic-forward lead (SN378);
  - signed flow (SN379, 15 events);
  - expiry pressure (SN372, 9 events);
  - Hong Kong reopen (SN370);
  - NIFTYBEES (SN369, no data).
- **SN367:** a visible ₹750 is lost on the 58% of positions that time out at −₹851.
- **SN373:** a resting limit loses the winners.
- **SN374:** never pay spare cash down to the day-stop cover.

**Frozen forward:** `sn366/fw7.py` (SN380, AUCTION ITM arm), scored with fw5 after SN300a's 20th session. fw6 amendment B1: expiry-day rows are research only.

**Runtime:** no change. Still awaiting "deploy": SN329, V8 shadow.

## November 16 (evening) - SN351–SN365: the wage corrected (₹785 a session, not ₹881), the auction's direction is priced, opening premium is rich, no state has room; forward scorers fw5 (auction queue pressure) and fw6 (CAS 2.0 closing window) frozen (research only, nothing deployed)

**Owner (Nov 16):** the auditor's SN351–SN360 (`docs/SN351_SN360_RESEARCH_BRIEF.md`) plus five own slots, "one strategy essence, slot, then give it time". Plan `cbdbc54c` with amendments A1–A6, each committed before that slot's numbers. Results: `docs/research/fno/2026-11-16-sn351/README.md`.

**The wage (SN352 / SN363):**
- **The auditor's ledger finding is right:** SN342 counted ₹71,250 of growth cash twice.
- **The cash-funded journal** (daily identity on every session; Gold's day nets unchanged) pays **₹785 a session at ₹205** (₹318 at ₹400), with 2023 paying nothing.
- **Never-failing salaries:** ₹500 a month with the owner's ₹60k; ₹4,500 with ₹1.2 lakh. ₹750 a session every month needs ₹3.7 lakh at ₹205 and is impossible at ₹400.

**Signals:**
- **SN353 auction:**
  - the packet fields are now known (`open` = indicative price, `volume` = indicative matched quantity, buy / sell = total queued quantities; NSE order entry 09:00–09:10);
  - the gap's direction is information (+₹183 gross a trade, ₹326 above a coin flip) but −₹30 at ₹205;
  - the queue-pressure arm is frozen forward in `sn351/fw5.py`.
- **SN361:** an option bought at 09:16 loses ₹80–130 a leg to volatility normalization by 10:15 beyond midday's rate, in every year.
- **SN351:** no entry state has room at ₹205 (the hindsight ceiling is about ₹1,050 a lot; the realized payoff is −₹295 at 20 minutes).
- **SN362:** Gold via SENSEX options fails.
- **SN365:** the auction tells nothing about Gold's trades.
- **SN359:** V8's order lifecycle on real 5-level depth keeps Gold's modelled return (₹205 stress conservative at Gold's sizes).
- **Blocked or not triggered:** SN354 / SN356 blocked (no GIFT or bank data; BANKNIFTY lot 30 mostly unaffordable); SN355 untestable here; SN357 / SN360 not triggered.
- **Frozen forward:** SN364 in `sn351/fw6.py`, which needs the recorder to 15:46 (SN329, not deployed).
- **Not run:** SN358 (Gold 2022) is the next round's first slot.

**Runtime:** no change. Dev-only items still awaiting "deploy": SN329, V8 shadow.

## November 16 (late afternoon) - SN331–SN350: no short-horizon option edge at any clock; Gold V8 = Gold v5; the wage comes from Gold's capital; V8 shadow keeps its own inventory (research + Dev runtime, not deployed)

**Owner (Nov 16):** the auditor's SN331–SN340 (`docs/SN331_SN340_RESEARCH_BRIEF.md`) plus ten own slots. Plan `95287d3f`; results in `docs/research/fno/2026-11-16-sn331/README.md`.

**Gap-day ideas:**
- **Failed-break reversals have no room (SN331 / SN345):** 0.5–2.1 index points in 5 minutes; −₹70–89 a trade even at zero stress; −₹131 to −₹169 gross at real archive prices.
- **The minute reversal fails below every random book (SN344, 2019 included):** any entry right after a fast move costs about ₹95 a lot more than a random one.
- **Closed:** rebalance days (SN335).
- **Not triggered:** SENSEX (SN334).
- **Already answered by SN264:** the expiry book (SN343).
- **Frozen for the forward window** (scored once after Dec 23, `sn331/fw4.py`): the packet versions SN332 / SN333 / SN349, the one-wallet score SN340 and V8 fill realism SN346.

**Gold V8:**
- **Lot ceiling:** 12 lots on real depth (SN341).
- **Reserve:** a fixed ₹30k spare reserve stalls Gold once the wallet grows, so keep one wallet of spare cash (SN339).
- **The wage (SN342):** reserve = one wallet pays ₹881 a session at ₹205 stress (₹414 at ₹400), in lumps (14 of 45 months).
- **Rejected:** NO_STAND half-size gap fill (SN347), 8.51 → 6.98 lakh.
- **More growth steps (SN348):** 4 / 5 steps make +37% / +82% net with deeper bad months. They fail the frozen rule, so this is the owner's risk choice.
- **V8 configuration (SN350):** Gold v5. The N11 2022 exam (SN336) needs its own round; the route is recorded.

**Runtime (Dev only, NOT deployed):**
- **SN337:** the V8 shadow keeps its own inventory (`sn_gold_v8_positions`): adds on V8's holdings and cash, exits sell what V8 holds. The auditor's 130-vs-65 case is a test.
- **SN338:** `python-engine/sn_gold_v8_orders.py`, the order-lifecycle state machine for the future live module (no broker), with 8 adverse-case tests.
- **SN329 follow-up:** `market_calendar` is imported at module level (an import inside the timed quote-collection tick broke its 0.05 s deadline test).

## November 16 (afternoon) - Gold V8 shadow built in Dev (runtime, flag off, not deployed)

**Owner (Nov 16):** "Gold V8 … should be something that we are focusing to develop in real life."

**What changed:** commit `5d335190`.
- **New `python-engine/sn_gold_v8.py`:** beside every SN Gold paper entry, scale-in and exit, it records the exact real order Gold V8 would send, in the new table `sn_gold_v8_intents`. Gate 3 of `docs/research/fno/2026-11-16-sn316/GOLD_V8.md`. The order contract:
  - entry: BUY limit at the ask + 2 ticks;
  - a stop-loss order for the whole position;
  - scale-in: cash actually paid against the wallet (SN311's G1 rule);
  - exits: limit at the bid − 2 ticks, market on the day stop and at the 15:15 failsafe.
- **Hooks in `sn_gold.py`:** guarded by `_v8_record`, so a failure never changes the paper step.
- **No broker call:** a test enforces it.

**Flag:** `SN_GOLD_V8_SHADOW_ENABLED` (default false).

**Verification:**
- `tests/test_sn_gold_v8.py` (8) and `test_sn_gold.py` pass;
- full suite 6,437 passed, 4 skipped;
- atlas regenerated.

**Rollout:**
- Deploy with SN329 (`52a77adf`) on the owner's word, then set the flag true for the shadow weeks.
- The tick recorder's packets show whether each recorded order would have filled.

## November 16 (afternoon) - SN316–SN330: the partner's chart sequence fails, Gold's losses have no early signature, WK-H survives the 2020 crash, Dec 7 hours fixed in Dev, Gold V8 defined (research + one Dev runtime change)

**Owner (Nov 16):** the auditor's SN316–SN325 (`docs/SN316_SN325_RESEARCH_BRIEF.md`) plus five own slots toward a real-money **Gold V8** (v6 / v7 need about ₹5 lakh of margin).

**Results (`docs/research/fno/2026-11-16-sn316/README.md`; plan `657b74b9`):**
- **SN316 seal:**
  - NIFTY Jul–Dec 2019: 122 sessions;
  - Jan–Sep 2020: all 39 weekly expiries, with legs and hedge marks;
  - Jan 16 – Apr 2 2026: 52 one-second days.
- **SN317, the frozen WK-H crash exam (Jan–Sep 2020): PASS.**
  - Gold v7's leg +₹42,570 per lot; Mar 2020 −₹23,171 (bar −₹34,163). Unhedged straddle March −₹69,274.
  - WK-H stays margin-funded paper.
- **SN318, a one-minute break-and-hold on unseen 2019: FAIL.** −₹2.1 / −₹2.3 lakh a quarter, below every random book: short breaks snap back.
- **SN319–SN322, the partner's 1-minute / 30-second / 5-second chart sequence on one-second data: FAIL** (test Jan–Apr 2026).
  - The five-second pullback entry lost −₹357 a trade against −₹337 for entering on the break.
  - Only 12–20% of breaks ever offered ₹750 even in hindsight.
  - SN78's old picks lost again on their reserved window and are retired.
- **SN323–SN324, Gold's entry failures:**
  - 0 of 86 losers broke N11's setup level in the first minute; a bad first minute is as common among winners.
  - Cancelling failing TPB entries avoids ₹15.7k but misses ₹36.1k. Not adopted.
  - Entering TPB a minute late costs ₹29k, so the live module must be fast.
- **SN327, Gold's real-money risk:** no month's refills ever exceeded the wallet (most 63%; 20-session most 96%). Hold about one extra wallet for refills.
- **SN326, Gold v5 on unseen 2022:** blocked (the N08 → N11 replay stack); a step plan is in the README.
- **SN328, Gold V8** (`GOLD_V8.md`): Gold v5's rules (nothing else passed), plus a real-money execution contract and paper-to-real gates. The live module is the next slice, on the owner's word.
- **SN325:** the packet version of the chart sequence (`fw3.py`) is frozen and scored with SN300a after Dec 23.

**Runtime (Dev only, commit `52a77adf`, NOT deployed): SN329, NSE CAS 2.0 hours from Dec 7.**
- Derivatives close at 15:45; expiring index contracts stop at 15:30; the cash auction is 15:30–15:45.
- Implemented as date-aware `market_calendar` helpers plus the classifier, expiry cutoffs, partner windows, F&O tick gates, quote collector and tick recorder.
- Full suite 6,428 passed.
- Not changed: the expiry paper book's clocks, and the watchdog windows.
- Needs the owner's word to deploy before Dec 7.

**SN330:** the Windows task `SentinelTickCollect` (weekdays 16:05) runs `sn301/fwd2.py collect` (read-only on Production). Remove it with `schtasks /Delete /TN SentinelTickCollect /F`.

## November 16 (midday) - SN301–SN315: the forward test protected, Gold v5's own losses audited, the Dec 7 clock change found (research only, Dev)

**Owner (Nov 16):** use SN301–SN315 on the auditor's review (`docs/SN301_SN315_RESEARCH_AUDIT.md`): improve, agree or disagree; marginal learning in every slot; cut losses.

**The forward test (fixed before the first eligible session, Nov 18):**
- `docs/research/fno/2026-11-16-sn301/fw2.py` / `fwd2.py` replace the original collector and verdict (`sn286/fwd.py`, kept frozen and still reported as superseded):
  - a verified archive (manifest bytes + SHA-256, closed sessions only);
  - executable fills, exits and stops (depth for one lot, finite exit windows, unresolved = premium lost, slipped stops);
  - Gold day labels from day-close rows (GOLD / FLAT / UNKNOWN);
  - matched paired controls and one-wallet affordability;
  - an amended verdict SN300a that cannot pass on missing evidence (12 synthetic tests pass);
  - SN315: a pass opens a second block before anything is built.
- **Window:** session 20 is **Dec 23** (expiry days and Nov 24 skipped). Run `python fwd2.py collect` in that folder any evening and at least once by Dec 23 (35-day retention), then `python fwd2.py verdict` once.

**Gold v5's own losses (replay parity exact, 156 trades, ₹8,50,882):**
- losses are trades whose entry signal failed, capped at the 20% day room (stop overshoot ₹988 in all, no exits at untraded minutes);
- adds are worth +₹1.77 lakh, and the 3-ATR extension is neutral (+₹232 over 16 trades);
- the scale-in cash test never commits more than the wallet, and a "true cash" variant fails its frozen rule, so Gold v5 is unchanged;
- the real in-the-money costs at Gold's sizes match the model (−₹3.8 a lot), with ample depth.

**Other:**
- **Delay:** a one-minute delay costs at the entry on puts (−₹50–56 a lot); a late exit costs about ₹0.
- **Partner, order by order:** new trades after the give-back alert lost in 3 of 4 sessions; "no new trades after the alert" was better in 3 of 4. The coaching wording is the owner's call.
- **SN314:** from **Dec 7** F&O closes at **15:45** and expiring index contracts stop at **15:30**. About 15 engine files assume 15:40 (partner companion windows, F&O tick, quote collector, expiry cutoffs, tick recorder). See `SN314_CLOCKS.md`. A runtime slice is needed before Dec 7, on the owner's word.

**Where:** `docs/research/fno/2026-11-16-sn301/README.md`. Plan `94c772cd`, forward code `aefc40cb`, results `5aa1d546`.

**Runtime:** none changed; Production unchanged (read-only `docker exec`/`docker cp` of the tick folder and the SN Gold tables).

## November 16 (morning) - SN286–SN300: the auditor's brief tested; two packet candidates frozen for a forward verdict (research only, Dev)

**Owner (Nov 16):** test the auditor's SN286–SN300 brief (`docs/SN286_SN300_RESEARCH_BRIEF.md`), agree or improve.

**Scored on seen data:**
- **SN286, corrected holiday calls** (weekday full sessions before a weekday market holiday; executable 15:10 exit): positive on all four samples, but without the best day +4.2k / −3.0k / −5.1k / −14.4k. In Gold's wallet +₹18,016 over 33 calls, −₹741 without the best. A forward ledger only (SN298, next date Dec 24).
- **SN287:** the partner's green days were lost to entries added after the give-back alert (145% of the post-alert change). "No new entries after the alert" was better in 3 of 4 alert sessions.
- **SN288:** the partner's first-minute edge does not survive executable prices (−0.22% vs +0.09% for random entries; fills 0.35% above the ask). Shares only.
- **SN290:** a real one-lot ATM round trip costs ₹90–100 (straddle ₹190); the model is ₹4–9 conservative; a one-minute delay is ±₹310–410 noise.

**Frozen for the forward window** (tick recorder, the first 20 qualified NIFTY sessions from Nov 17, verdict once): SN291 (futures pressure), SN293 (lagging strike), SN294–SN296 diagnostics and exit challenger, SN298 holiday shadow.
- Run `python fwd.py collect` in `docs/research/fno/2026-11-16-sn286` before ~Dec 20 (the recorder keeps 35 days).
- Then `python fwd.py verdict` once.

**Where:** `docs/research/fno/2026-11-16-sn286/README.md`. Plan `d5cfb8f1`, scorers `d5168b0f`.

**Runtime:** none changed; Production unchanged (read-only reads of the tick folder, E03.2 and paper DBs).

## November 16 (morning) - SN276–SN285: every earlier gap-day signal combined, on all the data (research only, Dev)

**Owner (Nov 16):** "10 slots more … other perspective … same wallet … learn from the good points of strategies."

**Result: nothing passed.**
- On 1,465 pooled sessions (NIFTY Oct 2020 – Oct 2026 + SENSEX Oct 2024 – Apr 2026):
  - the walk-forward LightGBM learners lost ₹1.3–1.8 lakh (2–4 of 10 half-years positive);
  - a vote of seven frozen signals lost after costs (−₹973 pooled, −₹53.9k at ₹400);
  - SN126-L was about zero on EXAM-N.
- **Calls on the session before a weekday market holiday** (ITM, 09:20 → 15:10) were positive on all four samples: +₹46.7k over 73 trades. They are post-hoc and fail the null.
- Inside Gold v5's wallet (in-sample, 2023 – Oct 2026) the calls added +₹14,970 (38 calls). Positive months went from 25 to 28 and the worst month from −₹38.5k to −₹20.5k.
- A forward paper watch, only on the owner's word.

**WK-H facts for the owner (Gold v7 band 0.8, per option lot, 368 weeks over 5 samples):**
- 57.6% of weeks won (avg win +₹4,331, avg loss −₹3,202);
- about 41% of position days green;
- longest losing run 6 weeks; worst week −₹18.9k.
- Not suitable for the partner: about ₹5 lakh margin, option selling, a futures hedge every 15 minutes, no forward record yet.

**Where:** `docs/research/fno/2026-11-16-sn276/README.md`. Plan `c300be88`, amendment `d53009ee`.

**Runtime:** none changed; Production unchanged.

## November 16 (morning) - SN251–SN275: Gold's gap days from Gold's own wallet, without margin (research only, Dev)

**Owner (Nov 16):**
- "use the same wallet that the Gold V5 is using … to trade on the Gold gap days … I don't want to use margin because there is potential of unlimited loss … the amount we can refill [is] by max the wallet's full amount";
- also asked why WK-H is not hedged with options only ("much less risk … the deposit needed will be also much less").

**Result: no gap-day strategy passed.**
- **Options-only WK-H** (wings instead of futures, SN251) lost on 4–5 of the 5 samples in every structure: −₹2.1 to −₹2.7 lakh per lot, against +₹3.9–4.2 lakh for WK-H with futures. The wings fix the risk (iron fly 1.0: at most ~₹4,200 per lot) and cost about as much as the weekly edge.
- **Two new unseen buyer exams** (NIFTY Oct 2020 – Mar 2022, SENSEX Oct 2024 – Apr 2026): the old hot-day watches failed both (SN95-L −₹17,654 / −₹8,541).
- **Buying an option every session** loses ₹150–660 per lot per day on every sample (SN255).
- **Thirteen new studies** failed their frozen rule:
  - weekend and overnight holds; multi-session swing; calendar and events;
  - opening gaps; the cheap weekly straddle; a LightGBM move-size model; gap-day afternoons;
  - an overnight index ETF; pre-holiday calls (positive on all four samples, but it failed the null and was a post-hoc pick).
- **Daily wage (SN269):** Gold v5 alone averages about ₹900 a session (2023 – Oct 2026). A wage pot pays ₹500–750 every session over years, but the owner advances ₹0.5–3.1 lakh first, depending on the start month.

**Where:** `docs/research/fno/2026-11-16-sn251/README.md`. Plan `fb7e7523` (amendment `c22d0b0f`), results through `4f91377e`.

**Runtime:**
- No runtime file changed.
- Production `c6cbceb1` (PR #140) carries SN251–SN257's research files only.
- Gold v7 (Gold v5 + WK-H) stays on Production paper, placing no orders.

**Next:**
- Mon Nov 16 15:15: the first WK-H paper entry ("🥇 Gold v7 · WK-H (paper): sold …", a `gold_v6_wkh_weeks` row).
- The 2020 crash test after the download.
- Pre-holiday calls: a forward paper watch only on the owner's word.

## November 16 (morning) - Deployed: Production `c6cbceb1` (PR #140: N16-RV partner review timeout fix)

**Authority:** the owner, Nov 16 ~08:00: "Both quick unblock and real fix do both and do it quick and then through dev usual path, deploy right now."

**Release:** PR #140 (`codex/production-correction-hedge-p0` at `b90d9f19` → `evolve/smart-strategies`), merged as `c6cbceb1` at 08:22 IST.
- Runtime: `partner_coach.py`, `partner_insights.py` and `partner_trade_paths.py` (engine), plus `routes/partner-kite.js` and `routes/proxy.js` (gateway), with tests.
- The other commits in the PR are docs and research only (SN251–SN257 under `docs/research`, the Gold v7 deploy record).
- No backup, by the owner's rule (code only; no schema, data or `.env` change).

**Deploy (runbook), Monday 08:23–08:26 IST, before the open:**
- Fast-forward to `c6cbceb1`.
- Built python-engine (27 s), node-gateway (40 s) and agent (59 s) one at a time, with `SENTINEL_RELEASE_SHA` and `SENTINEL_BUILD_UTC=2026-11-16T02:52:46Z`.
- Stopped autoheal, force-recreated all three, restarted nginx, started autoheal.
- All services healthy at 08:25:40. `verify_deployment.py` exited 0. Receipt: `sentinel-operations\release-receipts\c6cbceb1….json`.

**After (live):**
- Inside the engine, `_dt_text` and `_bar_time` are present.
- `/partner/review?days=30`: 200 in 1.11–1.35 s (was 5.63–5.84 s). `/partner/review/days`: 1.12 s. `/partner/coach?days=30`: 1.31 s (was 5.86 s).
- The gateway's `/api/partner-kite/review` is live (401 without a session) with the 20 s wait.
- No engine or gateway errors since the restart. The Kite token was re-armed at the second try. The gateway's startup holiday fetch raced the engine again (harmless fallback).

**Next:** the partner reopens the review from the Telegram button and gets the page. If it is ever slow again, the page now says "taking longer than usual" instead of "unreachable", and the gateway log shows `proxy_error … aborted`.

## November 16 (morning) - N16-RV handover: partner review timeout fixed in Dev

- **Evidence (Production, read-only):**
  - gateway log `proxy_error path=/partner/review err="This operation was aborted"`, responseTime 5015 / 5009 ms, at 07:52:54 and 07:53:09 IST;
  - engine healthy, 0 restarts;
  - a direct in-engine `GET /partner/review?days=30` returned 200 in 5.63–5.84 s (142,390 bytes);
  - cProfile: `partner_coach._dt` was called 1,148,745 times.
- **Equivalence (Production data, fixed clock 2026-11-16 08:00 IST, Dev modules loaded in memory in the Production engine container, nothing written):**
  - days=30: hash `0b637e0c2116873b` both ways, 6.03 s → 1.42 s;
  - days=120: hash `90d74ce6ee188ec4` both ways, 5.57 s → 1.08 s.
- **Tests:**
  - `pytest tests/test_partner_review_speed.py` plus the partner coach, insights, lessons, review-pdf and watch files: 268 passed. The 4 new tests failed on the pre-fix code, checked in a throwaway worktree.
  - Full engine suite: see the commit message.
  - Gateway `npx jest -w 2`: 516 passed. `db.test.js` and `backlog-reconciliation.test.js` fail as before: no `better-sqlite3` binding on Windows Node 24, a known environment limit.
- **Config and migration:** none. No `.env` change, no schema change, no stored-data change.
- **Status:** Dev commit on `codex/production-correction-hedge-p0`. The PR, merge and deploy are recorded in the follow-up section once they are done.

## November 15 (night) - Deployed: Production `052a6d6e` (PR #139: Gold v7 on paper = SN Gold v5 + WK-H, band 0.8)

**Authority:** the owner, Nov 15 night: "go ahead, let us build the Gold V7 in production … Go ahead. Deployed in production. Let us test it on paper for some Days."

**Release:** PR #139 (`codex/production-correction-hedge-p0` at `8bc45361` → `evolve/smart-strategies`), merged as `052a6d6e`.
- Runtime: `python-engine` only (`sn_wkh.py`, `config.py` `SN_WKH_*`, one guarded hook in `fno_orchestrator.py`, tests). The rest is research and docs.
- New tables only (`gold_v6_wkh_*`, created at the first tick). No migration, no `.env` edit.
- **Paper, no orders.**

**Backup:** none, by the owner's rule (code-only release, new tables only).

**Deploy (runbook), Sunday 22:16–22:21 IST:**
- Fast-forward to `052a6d6e`.
- Built python-engine, node-gateway and agent one at a time, with `SENTINEL_RELEASE_SHA` and `SENTINEL_BUILD_UTC=2026-11-15T16:46:32Z`.
- Stopped autoheal, force-recreated all three, restarted nginx, started autoheal.
- `verify_deployment.py` exited 0. Receipt: `sentinel-operations\release-receipts\052a6d6e….json`.

**After (inside the engine, `-u quantuser`):**
- `SN_WKH_ENABLED` True, band 0.8, label "Gold v7", wallet ₹5,00,000, 2 lots per unit, every 15, freeze 14:30;
- `SN_GOLD_ENABLED` True (₹30,000); `FNO_DISABLE_PAPER` False; `FNO_LIVE_TEST_ENABLED` False;
- the hook is present; all services healthy.

**Next:**
- **Mon Nov 16 15:15:** the first WK-H entry for Tuesday Nov 17's expiry. Check the owner's "🥇 Gold v7 · WK-H (paper): sold …" line and the `gold_v6_wkh_weeks` row.
- **Tue Nov 17:** hedge checks from 09:15 (`gold_v6_wkh_orders`); the expiry-day hedge close at 15:24.
- **Wed Nov 18 09:15:** settlement.
- Also on Mon Nov 16: the tick recorder's first live day, and SN Gold v5 paper.

**Rollback:** `SN_WKH_ENABLED=false` and recreate the engine, or redeploy `826f0727`. Gold v6 is `SN_WKH_BAND=0.6`.

## November 15 (evening) - Gold v7 = Gold v6 with WK-H's hedge band 0.8 (Dev default; deploy on the owner's word)

**Authority:** the owner, Nov 15: "give me a Gold V7 if possible". Research SN231–SN250 (`docs/research/fno/2026-11-15-sn231`, frozen rule; SN245 chose it).

**Change:**
- `config.py` `SN_WKH_BAND = 0.8` (was 0.6) and a new `SN_WKH_LABEL = "Gold v7"`, used in WK-H's owner messages;
- `sn_wkh.py`: docstring and message prefix only;
- no table or behaviour change other than the band.

**Why:**
- Over Jan 2023 – Oct 2026 with SN Gold v5: 33 of 46 months positive against 31, worst month −₹28,981 against −₹38,228, net +₹13.71 lakh against +₹11.96 lakh.
- Fewer futures orders (531 against 868 on DEV), so quiet months stop bleeding charges.
- **Weaker in fast markets:** NIFTY 2021–22 and SENSEX earned less than with 0.6.

**Verification:**
- `tests/test_sn_wkh.py` + `tests/test_sn_gold.py`: 33 passed. The settings test pins Gold v7 to `results-sn245.json` and the research's H15x2 band 0.6 as Gold v6.
- The full suite is recorded in the commit.

**Rollback to Gold v6:** `SN_WKH_BAND=0.6` and `SN_WKH_LABEL="Gold v6"` in the engine `.env`, then recreate the engine.

**Remaining:**
- a deploy on the owner's word;
- the pre-registered NIFTY 2020 crash test once that download completes;
- a Kite basket-margin check.

## November 15 - Gold v6 = SN Gold v5 + WK-H, the hedged weekly straddle (Dev only; deploy on the owner's word): `python-engine/sn_wkh.py`

**Authority:** the owner, Nov 15: "That gold v5 + wk-h is the new gold v6 … I allow you to do that in Dev right now … this will be our baseline, and we will be calling this Gold V6." Dev only; Production stays `826f0727` until the owner says deploy.

**Problem / plan slice:**
- Add WK-H, the gap-day leg that passed the unseen NIFTY 2020–21 exam (SN228), beside SN Gold v5 (`sn_gold.py`, unchanged), on paper.
- **Contract:** the frozen research rules of `docs/research/fno/2026-11-15-sn221/wk3.py` (`("STRADDLE", "M", "settle", "H15x2")`), on live Kite quotes; never an order.

**What runs (`sn_wkh.py`):**
- **Entry:** at the first F&O tick in 15:15–15:19 on the first session after the last weekend or holiday before the nearest NIFTY weekly expiry (every calendar day from today to the expiry is a session, and yesterday was not).
  - It sells the ATM call and put at the bid: the strike with the closest call and put mids, ties to the index. 2 lots per ₹5 lakh unit (`SN_WKH_WALLET` ₹5,00,000).
- **Hedge:**
  - from the next session, the first tick of each 15-minute slot (09:15 … 15:15; on expiry day none from 14:30) computes the straddle's Black–Scholes delta (σ fixed at entry from the straddle; the session clock with 0.15 a night);
  - when |2 × delta + futures lots| > 0.6, the futures are reset to −round(2 × delta) lots, bought at the ask and sold at the bid;
  - the contract is the first NIFTY future expiring on or after the option expiry.
- **Expiry day:**
  - the futures are sampled once a minute from 15:00 and closed at their mean at the first tick from 15:24 (the F&O tick window ends 15:25);
  - the options settle at the official close, read at the next session's first tick from Kite's previous close, with intrinsic value charged as a round trip;
  - if the engine missed the expiry close with a hedge open, or missed the next session, the week is `UNRESOLVED`, never guessed.
- **Money:**
  - option charges from `fno_costs`;
  - futures charges from the Zerodha schedule in `fut_charges` (STT 0.02% on the sell);
  - the research stress (₹100 per option leg-lot and per futures lot-order, +₹100 before 09:20) is kept as `net_stressed`.
- **Quotes:** `kite.get_quote_by_instruments` on the management lane, only when needed (entry, 15-minute checks, the 15:15 mark, expiry-day samples, settlement). It runs at most once per 15-minute slot, plus the mark, plus one read a minute on expiry afternoon.
- **Messages to the owner:** "🥇 Gold v6 · WK-H (paper): …" for the sale, each futures order, the 15:15 value on the days in between, the hedge close, and the week's result.
- **Tables (new):** `gold_v6_wkh_weeks`, `gold_v6_wkh_orders`, `gold_v6_wkh_marks`, `gold_v6_wkh_wallet`.
- **Settings:** `SN_WKH_*` in `config.py`; on by default in Dev. Off with `SN_WKH_ENABLED=false`.
- **Hook:** one guarded call in `fno_orchestrator._manage_single_leg_books` after SN Gold, skipped with `FNO_DISABLE_PAPER`.
  - It also runs in fast-exit passes; slots, marks and the once-a-minute sample guard keep the quote reads bounded.

**Verification (Nov 15):**
- `tests/test_sn_wkh.py`: 13 passed. They cover the rules against `wk3`'s delta, clock, futures charges and settlement, and the entry day matched to `wk3.k_of("M")`. They also run a full Thursday-expiry week on a temporary database, the quote budget, the missed-expiry `UNRESOLVED` path, the disabled switch, and the absence of any order path.
- `tests/test_sn_gold.py`: 20 passed.
- The full suite: **6,419 passed, 4 skipped, exit 0** (11:39).
- Atlas regenerated (312 modules).

**Not verified:**
- live Kite quote packets for the index key `NSE:NIFTY 50` with `ohlc.close` at the next open (the same call shape as `expiry_paper.py`);
- Zerodha margin for 2 short ATM lots + 2 futures lots, which the owner can check in Kite's basket.

**Rollout / rollback:**
- Rollout is a deploy on the owner's word; the first Monday 15:15 after it is the first entry.
- Rollback: `SN_WKH_ENABLED=false` and recreate the engine, or redeploy `826f0727`. New tables only; nothing else reads them. SN Gold v5 is untouched.

**Remaining work:**
- the first live week's checks: the sale message, `gold_v6_wkh_orders` at the 15-minute marks, the expiry-day hedge close, settlement at the next open;
- SN231–SN250 research (Gold v6's bad months, a Gold v7).

## November 13 (night of Nov 12) - Deployed: Production `82b08371` (PR #137: SN Gold v5 paper module)

**Authority:** the owner's word, Nov 12 night: "push that merge that and deploy it in production ... restart and rebuild everything right away"; and "if you think 30,000 starting amount is better than I am fine with that".

**Release:** PR #137 (`codex/production-correction-hedge-p0` at `bae3a524` → `evolve/smart-strategies`), merged as `82b08371`.
- Runtime: `python-engine` only (`sn_gold.py`, `config.py` `SN_GOLD_*`, two guarded hooks in `fno_orchestrator.py`).
- New tables only. No migration, no `.env` edit.
- **Paper, no orders.**

**Backup:** none, by the owner's rule (code-only release; new tables only).

**Deploy (runbook):**
- Fast-forward to `82b08371`.
- Built python-engine, node-gateway and agent one at a time, with `SENTINEL_RELEASE_SHA` and `SENTINEL_BUILD_UTC=2026-11-12T17:45:01Z`.
- Stopped autoheal, force-recreated all three, restarted nginx, started autoheal.
- `verify_deployment.py` exited 0. Receipt: `sentinel-operations\release-receipts\82b08371….json`.

**After (inside the engine):**
- `SN_GOLD_ENABLED` True, start ₹30,000, 3 steps, day loss 0.20, stand 0.85, ITM by money per lot 17,500 / 20,000, scale-in at 1 ATR, extend at +25% with 3 ATR.
- `FNO_BOOK` N11; `FNO_LIVE_TEST_ENABLED` False.
- Gateway, agent and autoheal healthy; the engine and nginx were finishing start-up at the check.

**Next (Nov 13):**
- On the first N11 paper signal, check `sn_gold_positions` (or an `sn_gold_skips` reason) and the owner's buy message.
- After 15:20, check `sn_gold_days` and the summary message.

**Rollback:** `SN_GOLD_ENABLED=false` and recreate the engine, or redeploy `3ece6a8b`.

## November 13 - SN Gold v5 paper module (Dev, for deploy on the owner's word): `python-engine/sn_gold.py`

**The owner, Nov 13:** "whatever configuration ... of the best Gold that we have set it up to run tomorrow as an independent module ... push that merge that and deploy it in production ... restart and rebuild everything right away". Starting amount and refill rules were left to the agent.

**What runs:** SN Gold v5 (research `docs/research/fno/sn-gold/SN_GOLD_V5.json`), on **paper only**, beside the main book. The owner-facing rules are in `docs/SN_GOLD.md`.
- **Entries:** N11's live paper-record signals (NIFTY), plus R0.85's extra signals (stand-aside at 0.85 against N11's 0.9), taken from the same chain snapshot when N11 records them. One position at a time.
- **Size and strike:**
  - lots = floor(W / 15k), halved on N11's low-volatility days;
  - the deepest in-the-money strike every lot fits (by wallet per lot);
  - a 20% day stop.
- **Scale-in:** once, at a 1-ATR future move, to the full wallet inside the day room.
- **Exits:** with N11's paper lot; winners ≥ +25% kept on a 3-ATR trail to 15:10; failsafe 15:15.
- **ATR:** from Kite 1-minute candles of the front future (completed minutes).
- **Wallet:** ₹30,000 (the owner left the amount to the agent; SN70/SN71); losing days refilled; +50% after net profit = wallet, at most 3 times (₹1,01,250); booked after 15:20.
- **Messages:** owner messages fire-and-forget.
- **Tables:** `sn_gold_positions`, `_days`, `_wallet`, `_skips`, `_bars` (new tables only).
- **Settings:** `SN_GOLD_*` in `config.py`; off with `SN_GOLD_ENABLED=false`.
- **Hooks:** two guarded hooks in `fno_orchestrator.py`, after `fno_n11.record_paper_signal` and after `fno_n11.tick`.

**Verification:**
- `tests/test_sn_gold.py`: 20 passed.
- The full suite: 6,385 passed, 4 skipped (exit 0, 11:39).
- Atlas regenerated.

**Rollback:** `SN_GOLD_ENABLED=false` and recreate the engine, or redeploy the previous release. No existing table changes.

## November 13 - SN51–SN75 (research, Dev only): SN Gold v5, frozen beside v3/v4

**Study:** `docs/research/fno/2026-11-13-sn51/` (README, lab built from frozen v4; `d1d5f2ba`). Frozen in `docs/research/fno/sn-gold/` with verifiers (v3, v4 and v5 all reproduce) and tags `sn-gold-v3`, `-v4`, `-v5`.

- **v5 = v4 + R0.85's extra entries + scale-in at a 1-ATR index move + pyramid to the full wallet** (inside the day room). Net at the end:

  | Wallet | v5 | v4 |
  |---|---:|---:|
  | A | +₹1,51,155 | +₹1,30,530 |
  | B | +₹1,76,846 | |
  | C | +₹2,80,508 | |
  | G3 | +₹3,99,906 | +₹3,26,853 |

- **Held out:** v5 is picked A 4/4, G3 4/4, B and C 3/4.
- **Risk:** survives +₹400 stress, 1–2% premium slippage, 2-minute delays and partial fills. One year at ₹15k: median +₹36.5k, 3.5% losing years.
- **Real account with no refills:** ₹30k never dies over 15 start quarters; ₹15k dies 3 times.
- **Closed:** OI, ADX and recent-form sizing; day profit locks; a 30% day limit; 15:20 holds.
- **No profit cap exists in Gold.** "Stop after k" caps size; uncapped growth is not achievable at real fills.

**Status:** research only. Forward: `sn-gold/FORWARD_V5.md` (N11 signals only until R0.85 has a live record).

## November 13 - SN31–SN50 (research, Dev only): SN Gold v4; v3 and v4 frozen with verifiers and tags

**Study:** `docs/research/fno/2026-11-13-sn31/` (lab copy, README; `84930331`).
- **Freeze:** `docs/research/fno/sn-gold/` holds `gold_v3.py`/`gold_v4.py` (frozen harness copies), `SN_GOLD_V3.json`/`SN_GOLD_V4.json`, `verify_gold.py`/`verify_gold_v4.py` (both reproduce) and the tags `sn-gold-v3`/`sn-gold-v4`.
- **v4 = v3 + in-the-money depth by money per lot** (< ₹17.5k 1, < ₹20k 2, else 3):
  - A +₹1,30,530 (unchanged), B +₹1,59,282 (held-out pick every fold), C +₹2,27,949, G3 +₹3,26,853, G5 +₹5,45,819;
  - ≥ v3 at +₹300 and +₹400 stress.
- **Plateaus:** v3's extension and volatility parameters sit on plateaus.
- **Rejected:** more scale-ins, restricted scale-ins, intraday-volatility sizing, trades-per-day caps.
- **Risk:**
  - one year at ₹15k: median +₹31,369, a 4.7% chance of a losing year, refill median ₹24,154;
  - removing the 10 best days of 742 leaves +₹30,055, so profit is concentrated in a few days;
  - 2023 losses are TPB's.
- **Owner levers:** step after 50% profit gives G3 +₹3,53,995 with the same worst day; ×2 steps are bigger but riskier.

**Status:** research only. The forward check is `sn-gold/FORWARD_V4.md` (from Nov 13).

## November 12 - SN19–SN30 (research, Dev only): SN Gold → v3; ITM-when-affordable and scale-in kept, eight ideas rejected

**Study:** `docs/research/fno/2026-11-12-sn19/` (`gold.py` harness, README, `FORWARD.md`; `c3d0d767`). Every idea is scored at every wallet with per-year tables.

- **SN Gold** (owner's name): N11's entries and exits, winners past the clock kept with a 3-ATR index trail, volatility-halved lots, grow from ₹15k stopped after step 3. Result: +₹2,40,189.
- **v2:** + one strike in the money when the wallet can pay (SN19b). The held-out pick in every fold for A/B/C; G3 +₹2,65,466.
- **v3:** + scale-in of 1 lot at +10%, only when the whole position fits the day limit (SN28). G3 +₹3,25,635, the held-out pick in all 4 folds. Refilled ₹2,12,221; worst day −₹10,119.
- **SN26:** v3 is still positive at +₹400 stress and with every entry 1 minute late.
- **Rejected:** second chance after a loss, time-of-day / recent-form / gap sizing, hedges, debit spreads, scale-out. SN29 (all lots every day) is optional.
- **Fix found:** the first scale-in could break the 20% day limit; it is now refused when the position doesn't fit.

**Status:** research only. The v3 forward check (from Nov 13, ≥ 20 trades) is frozen in `sn19/FORWARD.md`.

## November 12 - SN16–SN18 (research, Dev only): each idea scored at every wallet (A ₹15k, B ₹20k, C ₹30k sized, growth caps)

**Study:** `docs/research/fno/2026-11-12-sn16/`. The benchmark reproduces in every wallet.

| Idea | Result |
|---|---|
| **SN16:** keep N11 winners past its clock with a 3-ATR index trail | A +₹1,13,567; C +₹2,10,231; growth after 3 steps +₹2,40,189 (+₹38.6k). Held out it helps only the growing wallet (+₹2,37,980 against +₹2,01,565) |
| **SN17:** re-enter after winners | Loses at every wallet |
| **SN18:** size by days to expiry | Worse than the volatility rule |

**Status:** research only.

## November 12 - SN10–SN15 (research, Dev only): six iterations; wallet size and volatility sizing help, everything else doesn't

**Summary:** `docs/research/fno/2026-11-12-sn15/README.md` (`dc008ce4`).

| Iteration | What | Result |
|---|---|---|
| SN10 | Expiry mornings on 10-second bars (56 days) | Not proven: the pick made −₹20,705 on Apr–Sep 2026 |
| SN11 | Exit before the dip | Every variant worse; the benchmark is held out every year |
| SN12 | Wallet size | ₹20k at 1 lot +₹1,24,093 (buys N11's own contract) |
| SN13 | Second lot only on high-volatility days at ₹30k | +₹2,08,778, refill ₹1,55,737, 2023 −₹1,011; a 10% day limit is worse |
| SN14 | Growth-cap tables per year | In the README |
| SN15 | Forward check frozen | `sn15/FORWARD.md`: A ₹15k / B ₹20k / C ₹30k volatility-sized, from Nov 13, ≥ 20 trades, from `fno_n11_paper` |

**Status:** research only. In-sample entries.

## November 12 - SN09 (research, Dev only): option open interest - NOT PROVEN; benchmark stays

**Study:** `docs/research/fno/2026-11-12-sn09/` (freeze `627d8af8`).
- **OI entries on N11's empty days** (PCR shift, writer flow, OI walls; 10,500 rule sets): held out −₹1,80,378, against random at −₹1,57,721.
- **OI flow as a filter on N11's trades:** held out +₹71,964, against the benchmark's +₹1,11,995. Some settings halve the losing days in-sample, but they are not stable.
- **10-second data** exists only for 27 expiry days.

**Status:** research only.

## November 12 - SN08 (research, Dev only): N11's quality rules relaxed - every relaxation loses; benchmark stays

**Study:** `docs/research/fno/2026-11-12-sn08/`.
- **Setup:** N11 through its lab chain with the stretched skip, the low-day direction rule and the 14:00 cutoff relaxed (8 books × 4 years).
- **In the ₹15,000 wallet:**
  - all relaxed: −₹23,477, trading on 250 days;
  - the best relaxation (LATE): +₹97,851;
  - the benchmark: +₹1,11,995.
- **Held out:** the benchmark is picked every year. N11's quality rules are its edge.

**Status:** research only.

## November 12 - SN07 (research, Dev only): the real N11 with big-money rules off; zero-delay entry - benchmark stays

**Study:** `docs/research/fno/2026-11-12-sn07/` (`a746c705`).
- **Setup:** the N11 lab chain (parity exact, all four years), with kill switches, drawdown halt, premium cap and stand-aside off, plus 6 trades a day and 3 open positions.
- **In the ₹15,000 wallet:** +₹90,287 against the benchmark's +₹1,11,995. 63 more engine trades, almost all in 2023: 2023 went from −₹7,059 to −₹30,644.
- **N11's no-trade days come from its setups not appearing,** not from its money rules.
- **Entering at the 5-minute bar's closing minute** (no delay): +₹1,08,818, no gain. A 2-minute shift would be look-ahead and is invalid.

**Status:** research only.

## November 12 - SN06 (research, Dev only): N11's entry ingredients without big-money rules - NOT PROVEN; benchmark stays

**What was searched** (`docs/research/fno/2026-11-12-sn06/`, freeze `77c3c49b`, results `aaa21833`):
- 5-minute or 1-minute setups, the daily ADX gate (from all 966 trading days), the DMI direction and N11-style exits;
- no stand-aside, kill switches or premium cap, trading on ≥ 25% of sessions;
- 15,600 rule sets.

**Results:**
- **Held out:** 1 of 4 years positive, −₹62,251, against random behind the same gates at −₹1,50,624. It beats random, but it loses.
- **The combination** (N11 on its days, SN06 on the rest): +₹2,00,937 in-sample, but **+₹68,243 held out**, below the benchmark's +₹1,11,995.
- **Per-year wallet-stop tables** for the benchmark are in the README.

**Status:** research only; the SN02 forward check from Nov 13 is unchanged.

## November 12 - SN04 + SN05 (research, Dev only): more trading days lose money; N11 alone stays best for ₹15,000

**The owner's question:** why so many no-trade days? Make it active, not a filter system, and give the wallet stops per strategy.

**SN04** (`docs/research/fno/2026-11-12-sn04/`, freeze `8bf68ae2`):
- active entries (trading ≥ 50% of sessions) with N11-style index exits;
- 15,600 rule sets;
- held out: −₹1,51,769, against random entries with the same exits at −₹1,42,961. **NOT PROVEN.**
- The edge is in N11's selection, not its exits.

**SN05** (`docs/research/fno/2026-11-12-sn05/`, `1fc89f33`):
- 136 library strategies (2024–2026) in the ₹15,000 wallet;
- N11 alone made +₹1,19,054; the next best +₹20,426;
- a greedy mix held out made +₹1,08,411, worse than N11 alone; random books were never added.
- The wallet-stop tables for four N11 variants (steps 0–5) are in its `README.md`.
- Benchmark A: step 0 +₹1,11,995 (refilled ₹91,635); step 3 +₹2,11,670 (refilled ₹1,93,352, worst day −₹10,117).

**Status:** SN02 and its forward check from Nov 13 are unchanged. Research only.

## November 12 - SN03 (research, Dev only): 66 variants on the SN02 benchmark; none beats it held out

**The owner's follow-up:** beat the benchmark, have fewer losing days, simulate stopping the wallet growth after the 3rd, 4th, 5th step and so on, try fast exits, report the days won, lost and empty and the refills, and use the latest Zerodha charges.

**Study:** `docs/research/fno/2026-11-12-sn03/` (`382ebcc5`).
- **Charges:** checked against zerodha.com/charges on Nov 12; identical to `fno_costs`. Every result also carries +₹205 per lot per trade.
- **The benchmark** (SN02: N11's entries and exits, one lot, ₹15,000, the out-of-the-money substitute):
  - +₹1,11,995 over 742 sessions;
  - 55 won, 63 lost, 624 with no trade;
  - refilled ₹91,635; worst day −₹2,998.

**Three rounds, each change chosen on three years and scored on the fourth:**
- **Entry filters:** the best held-out was +₹1,08,692.
- **Exit changes:** quick profits and breakeven stops add winning days but cut profit. Quick profit at +₹500 made 73 winning days and lost ₹25,412.
- **N11's sister books** for more days: more losing days.
- **No new trade once the day is up ₹1,500:** +₹1,06,990.
- **Strike shifts and 2 lots:** no better held out.
- **Confirming before buying:** misses the winners.
- **Leaving trades that aren't working:** more losing days.
- **The held-out picks** chose the benchmark, or something worse.

**The wallet, stopped after step k** (1 lot per ₹15,000):
- only 5 steps happened in four years;

  | Stop after | Profit | Refilled | Worst day |
  |---|---:|---:|---:|
  | step 2 | +₹1,58,636 | ₹1,62,852 | −₹6,744 |
  | step 3 | +₹2,11,670 | ₹1,93,352 | −₹10,117 |
  | step 4 | +₹2,72,521 | ₹2,25,122 | −₹15,158 |
  | step 5 | +₹2,92,818 | ₹2,29,766 | −₹15,158 |

- 2023 lost money at every cap.

**Status:** SN02 is unchanged. Its frozen forward check (`2026-11-12-sn02/FORWARD.md`, from Nov 13, ≥ 20 trades) is the only honest test. Research only.

## November 12 - SN02 (research, Dev only): N11's entries in the ₹15,000 wallet; the 10% cap is the wrong shape

**The owner's follow-up:** "Get it profitable", learn from N08–N012, with any data granularity. And "if at a certain point we stop increasing the wallet … and just continuously farm" the minimum, does that help?

**Study:** `docs/research/fno/2026-11-12-sn02/` (`4dbbc169`). Exploratory and in-sample: no freeze before the runs, all years seen.
- **Parity:** N11's stored one-year replays (`2026-11-02-fno-n11`, book N11), played in the SN01 simulator, match its entry and exit prices exactly.
- **One lot in a fixed ₹15,000 wallet, N11's own exits,** the strike 1 step out of the money when a lot costs over ₹15,000, ₹3,000 day limit:
  - +₹1,06,990 over four years at +₹205 per lot per trade;
  - by year: 2023 −7,059, 2024 +35,618, 2025 +34,109, 2026 +44,322.
- **Selling at the ₹1,500 target cuts that to +₹11,240.** The lock is the least bad overlay (+₹59,287 at a trail of 1.0 × target). N11's profit is in a few big winners.
- **Buying both a call and a put:** none of 648 combinations is positive in every year, even at +₹0. Dead.
- **Wallet:**
  - farming ₹15,000 forever made +₹1,11,995, worst day −₹2,998;
  - growing at most 2 steps made +₹2,39,621, worst day −₹6,751;
  - unlimited growth reaches 59 lots and is not believable.
- **2023 was the hardest stretch, not the easiest.** SN01 never grew the wallet at realistic costs, so growth was not why it lost.
- **Forward so far** (looked at, so not counted): the main paper book's NIFTY N11 trades Nov 2–11 were about +₹141 per lot over 7 trades.

**Frozen forward check:** `FORWARD.md`.
- Sessions from Nov 13, from Production's existing one-lot record `fno_n11_paper` plus the quote archive for the out-of-the-money substitute.
- PASS at ≥ 20 trades when net > 0 and net without the best trade > 0. That takes about 3–4 months.
- No runtime change is needed.

**Status:** research only. Real money only after a PASS and on the owner's word.

## November 12 - SN01 (research, Dev only): a ₹15,000 fixed wallet for a 10% day - NOT PROVEN

**The owner's idea, in their words:**
- "SN01 … specifically for the small amount … ₹15,000".
- "Earn exactly 10% … post charges … we sell all … and end the trading … for the day".
- "The risk amount will be 20% of the total wallet".
- Profits are banked and losses refilled, so the wallet stays fixed.
- The wallet grows 50% after 100% of it in profit, and the target grows 50% every 2 (or 3) steps.
- The owner's lock idea: once past 10%, lock 10% with a stop and let it run.
- SN01 runs beside the N11/N012 paper main book and does not replace it.

**Study:** `docs/research/fno/2026-11-12-sn01/`. Freeze `ca045b3c` (PLAN.md, rule, simulator, budget, 15 tests), results `07e692bf`.
- **Data:** NIFTY weekly options, 1-minute Breeze candles, 2023 – Oct 28 2026. That is 742 non-expiry sessions, all already seen.
- **Search:** 21,066 rule sets:
  - entries: ORB, MOMO, TPB, VWAPX, EMAX, FADE and PDX, alone or in pairs;
  - settings: stop, target, time, trail, 1–20 trades a day, strike, lots, bias and lock.
- **Checks:**
  - leave-one-year-out against a random-entry search with the same budget;
  - extra cost of +₹0, +₹100 and +₹200 per lot per trade.

**Result:**
- **Held-out years at +₹100:** 0 of 4 positive. The sum was −₹1,22,146, against random's −₹1,35,115. At +₹0 only 2025 was positive.
- **Every entry family loses about what random entries lose:** ₹194–219 per trade at +₹100, against random's ₹218. The more trades a day, the bigger the loss.
- **The final pick** (in-sample): one trade a day, ORB15 or MOMO5 with the daily trend, ATM, 1 lot, stop 8%, target 20%, lock 0.5.
  - Four years: +₹44,503 at +₹0, −₹13,803 at +₹100, −₹77,688 at +₹200.
  - The ₹1,500 target was hit on only 69 of 742 days.
- **The owner's wallet** (final pick, Jan 2023 → Oct 2026):
  - every3: +₹43,222 at +₹0; every2: +₹34,726. Both took 2 steps, to ₹33,750.
  - At +₹100 the wallet never grew.
  - Gross counting grew the wallet 5 times while making only +₹16,650. Count net.
- **Why it is hard:**
  - in hindsight, one ATM lot reached +₹1,500 on 92–96% of days;
  - a random side at 09:30 reached the target first on 54% of days, yet lost ₹1,79,368 over 741 days.
- **The lock idea helps** on the final pick: −₹13,803 against −₹32,533 without it at +₹100, and +₹34,726 against +₹28,041 at +₹0. All four held-out picks chose a lock. In-sample.

**Status:**
- Research only. No runtime change, no Production write, no order.
- The forward sessions Oct 29 – Nov 12 (forward-panel export `20261112T103005Z`) were left unseen for a later SN01 attempt.

**Next (owner's call):**
- Drop SN01, or run the final pick as a zero-cost paper shadow scored forward for at least 20 sessions.
- Real money only on the owner's word, by its own runbook.

## November 12 - Deployed: Production `3ece6a8b` (PR #136: N11 login reminders + N13 NIFTY-only paper main book)

**What was deployed:**
- The owner's word, Nov 12: "just deploy the latest changes in prod … and restart and rebuild it".
- PR #136 (`codex/production-correction-hedge-p0` at `aecbdbc2` → `evolve/smart-strategies`) was merged as `3ece6a8b`. It holds 9 commits on top of `65677dc6`.
- The release carries:
  - **N11** (`fdaaa0b8`): the partner's 08:00 login reminder, and the owner's 07:00 nudge sent after a late boot;
  - **N13** (`aecbdbc2`):
    - the N11 paper main book trades NIFTY only (`FNO_N13_MAIN_UNDERLYINGS="NIFTY"`); SENSEX signals are logged as `n13_shadow:<strategy>`;
    - the minute-look lock, built with `FNO_N13_LOCK_LOOK_SEC=0` (off);
  - the N13 research files and docs.
- The only runtime code is `python-engine`. There is no schema change, migration or `.env` edit. Paper only: no real orders, and the real-money settings are untouched.

**Backup: none kept (the owner's call).**
- What was done:
  - From 07:04 IST (pre-market), autoheal and the three app services were stopped.
  - A read-only check found no open F&O or paper trade rows. The six virtual overnight penny-shadow rows are paper-only.
  - An inventory (12,173 files, 8.57 GB) and `data.tar` (tar exit 0, 8.59 GB) were written to `backups\20261112-pre-3ece6a8`.
- What the owner decided: the C: drive was about 95% full, and the owner asked why a backup was needed. They were told it isn't required for a release that changes no stored data. On "else remove it", the integrity check was stopped and the folder deleted.
- **From now on:** routine deploys skip the backup. If a release changes stored data, the owner is told first.
- The older copies remain: Sep 11, Nov 8 (`pre-d763aee`) and Nov 10 (`pre-65677dc`).

**Deploy (runbook):**
- Fast-forward `65677dc6` → `3ece6a8b`.
- Built python-engine, node-gateway and agent one at a time, with `SENTINEL_RELEASE_SHA` and `SENTINEL_BUILD_UTC=2026-11-12T01:40:59Z`.
- Recreated all three, then restarted nginx and started autoheal again.
- `verify_deployment.py` exited 0. Receipt: `sentinel-operations\release-receipts\3ece6a8b….json`, all three at `3ece6a8b`.

**After:**
- All services healthy; nginx `/api/health` 200.
- In the engine:
  - `FNO_BOOK` N11;
  - `FNO_N13_MAIN_UNDERLYINGS` `'NIFTY'` (the main book takes NIFTY, not SENSEX);
  - `FNO_N13_LOCK_LOOK_SEC` 0.0;
  - `FNO_TREND_LOCK_ENABLED` True;
  - `PARTNER_WATCH_PROFIT_PROTECTION_ENABLED` True;
  - `PARTNER_WATCH_COACH_ENABLED` True;
  - `FNO_LIVE_TEST_ENABLED` False;
  - the second reminder at 08:00 (45-minute window); the owner nudge catch-up present.
- The scheduler holds `premarket_login_nudge` and `login_reminder_retry_tick`.
- The PC booted at 06:59, and the old engine missed the owner's 07:00 nudge (no `nudged` state). This is the case N11 fixes. After the deploy, the 07:20 retry tick sent the owner nudge (`nudged` 07:20:00) and the partner's first login reminder (`login_reminder` sent, attempt 1).

**Next:**
- **Today, Nov 12 (step 5 of the runbook):**
  - the 08:00 partner reminder (only if they are not logged in);
  - from the open, N11 SENSEX signals should appear as `n13_shadow:*` rejects in `fno_signal_log` and never as `fno_positions` rows;
  - NIFTY and SENSEX quotes, checked separately.
- **Minute lock:** re-score with `forward_cadence.py` on sessions from Nov 12, under the same rule, at ≥20 scored trades.
- **Rollback:** redeploy `65677dc6` by the same runbook, or set `FNO_N13_MAIN_UNDERLYINGS=NIFTY,SENSEX` in `.env` and recreate the engine. No migration needs undoing.

## November 11 - N13 build (Dev): the N11 paper main book trades NIFTY only; the lock-on-a-minute switch is built but off

Owner, Nov 11: "Go on do it and test if it works good else continue".

**1. NIFTY only (`FNO_N13_MAIN_UNDERLYINGS`, default `"NIFTY"`). ON.**
- `fno_orchestrator._single_leg_entries`: under `FNO_BOOK=N11`, another underlying's fired N11 signal stops before the chain snapshot. It is logged once per bar in `fno_signals` (`leg` FNO_PAPER, `n13_shadow:<strategy>`) and never traded. So it takes none of NIFTY's 3 trades a day, its 2 positions or its premium.
- The expiry book (`EXPIRY_PAPER_UNDERLYINGS`), analytics, the research archive and the real-money test (NFO only) are unchanged.
- Rollback: `FNO_N13_MAIN_UNDERLYINGS=NIFTY,SENSEX`.
- **Test** (forward only; SENSEX cannot be replayed, zero OI history):
  - Since Oct 1 the paper book's SENSEX trades were 12, with 3 winners, −₹10,596, against NIFTY's 15 at +₹2,966.
  - Since N11 (Nov 2), SENSEX was 6 trades and 0 winners, −₹7,053.
  - SENSEX caused one NIFTY refusal (Nov 11, 14:10, `trades_per_day`; +₹4,577 in the one-lot record).

**2. The lock on one look a minute (`fno_lock_cadence.py`, `FNO_PROFIT_LOCK_LOOK_SEC` via `FNO_N13_LOCK_LOOK_SEC`). Built, OFF (0).**
- How it works:
  - It wraps `fno_exit_rules.evaluate_single_leg_exit` unchanged; about 24 frozen studies bind that file.
  - On paper N11 positions the lock keeps its best and checks its floor only on looks ≥55 s apart, and sells on the first look under the floor. Stops, the trail, the time stop, the backstop and the 15:10 flat read every look.
  - It is never used for real money.
- **Declared forward check** (`FORWARD_CADENCE.md`, committed `4f56244a` before the run; result `forward-cadence.json`), on the recorded live looks from Oct 27 to Nov 11:
  - 14 of 19 exits were reproduced, and only 2 changed.
  - Position 48 (SENSEX, Oct 28) was ₹202.62 worse.
  - Position 58 (Nov 5 OR20) is unresolved. The archive has a 231 s gap at 13:47:54, against the 180 s rule; the arm was at ₹303.30 with floor ₹228.65 and the trail on. For reference only, not counted: the one-lot record trailed it to ₹252.20 at 14:22.
  - **Not passed, so the switch stays 0.**
  - Re-score on sessions from Nov 12 with the same rule once there are ≥20 scored trades. The live looks are recorded already, so nothing needs to run in Production.

**Tests and verification:**
- `tests/test_fno_lock_cadence.py`: 9 new tests. They cover the Nov 5 pattern (the 10 s cadence sells, the minute cadence holds); stops, backstop and hard flat on every look; paper N11 only; and the orchestrator loop.
- The SENSEX signal is logged once per bar as a shadow, with no snapshot and no entry, and trades again on rollback.
- `tests/test_fno_trend_lock.py` pins the 10 s cadence for its native-against-trend walk (its last two looks are 10 s apart).
- F&O subset: 878 passed before the pin. Full suite: 6,366 passed, 4 skipped (11 min 28 s).
- The atlas was regenerated (309 modules).

**Status:** Dev only, not deployed. Deployment needs the owner's word. The partner, expiry and penny books are untouched.

## November 11 - N13 (research, Dev only): the main F&O book against its shadows; keep the profit lock

- **Forward, Nov 3-11** (Production read-only): the paper main book made -₹2,997 over 10 trades (NIFTY +₹4,056, SENSEX -₹7,053 over 6 trades). The one-lot N11 record made +₹12,883 over 5, and panel B's TPB-alone arm +₹9,820 over 5.
- **Where the main book lost ground:**
  - the SENSEX legs, which the research never priced (zero OI history);
  - Nov 11: the 14:10 NIFTY OR20 put was refused `trades_per_day` after two SENSEX entries (the record made +₹4,577 on it);
  - Nov 5: OR20's lock sold a runner at 12:03, on a 10-second dip (the record trailed it to 14:22: +₹6,095 against +₹1,029).
- **Not a mistake:** Nov 9's TPB put was refused `expiry_day_block`, which follows the owner's rule.
- **Frozen study** `docs/research/simulation/2026-11-11-fno-n13/` (freeze `421068e4`, which re-froze `630f7b88` with no arm scored under the first; results `a0e80121`): the lock switched off per strategy and in full, on the five seen NIFTY windows, against N012-A.
  - N012-A is picked in every held-out window.
  - The lock off entirely costs ₹6,955 against N012-A, with a worst fall of 7.50% against 6.97%.
  - **N012-A stays.**
- **The gap is between the live book and its research, not in the rules:**
  - The live lock looks every 10 s, while the research and the one-lot record look once a minute. Live, the lock sold 19% of paper trades since Oct 1, against 7.7% in research.
  - SENSEX shares NIFTY's 3 trades a day.
- **Candidate fixes (the owner's call; nothing built or deployed):**
  - (a) the paper N11 lock judged on one look a minute, without confirmation, as researched; stops and the trail stay on 10-second looks. Score it first as a declared `fno_exit_cadence` arm (its rule: at least 20 scored trades, and a live lock changes only with the owner).
  - (b) NIFTY keeps its own 3 trades a day, and SENSEX becomes a shadow, or gets a separate allowance that never blocks NIFTY.
- The sealed Jan-May 2022 exam stays sealed. TPB-alone is judged by panel B's own rule on Nov 27.

## November 11 - N11: the partner's 08:00 login reminder, and the owner's 07:00 nudge after a late boot (Dev)

**What happened on Nov 11** (Production `65677dc6`, read-only):
- The partner said they did not get the messages that used to stop their losses.
- The trade watch never connected that day. Its 4,624 ticks from 07:19 to 15:40 were all `SKIPPED:not_connected`. There was no `login:2026-11-11` row and no partner order was read.
- The only partner messages were the 07:20 login reminder, the 09:00 GAMEPLAN and the 09:00 watch PROMPT. The bot's inbox shows no partner tap or reply since Nov 9.
- The public tunnel's own request list (since 07:20) has the owner's Kite login at 07:50 and no `/api/partner-kite/callback` at all. No partner login reached the system.
- The PC was shut down from the Start menu at 23:41 on Nov 10 and booted at 07:18 on Nov 11. The containers started at 07:19.

**Was it the N09/N10 release?** No.
- The watch skips every tick before any plan, stop or coach code while `partner_broker_sync.connected()` is False, and the partner never logged in.
- `watch_prompt` sent its PROMPT after the N09 GAMEPLAN, as designed.

**Why the owner's 07:00 message went missing:**
- The scheduler keeps its jobs in memory, so a 07:00 cron job is never made up after the engine starts later. `misfire_grace_time` only covers a running scheduler.
- The PC booted at 07:07 on Nov 9, 08:09 on Nov 10 (a holiday) and 07:18 on Nov 11. Before that, it booted between 05:52 and 07:00 on trading days.
- The partner's reminder has a 5-minute catch-up tick, so it still went (07:10, 07:20). The owner's nudge had none: a test even pinned "the owner's nudge is not repeated by it".

**The change (owner, Nov 11: "setup a reminder for them at 8am as well to login if they have not … i dont recieve the message to login in the morning at 7am that I used to"):**
- `partner_broker_sync.second_login_reminder`: from 08:00 to 08:45, once a day (`login_reminder_2`, the same `send_daily` claims and retries), only while no partner login is held. It always comes at least 30 minutes after the first reminder's last send, because a late boot sends the 07:00 one late.
  - Text: "🔑 You are not logged in to Zerodha yet today (Wed 11 Nov). Until you log in, the trade watch is off: no buy plans, stop checks or loss warnings. Tap the button below." It carries the partner's own login button.
- `daily_bootstrap._owner_nudge`: the owner's nudge is now once a day (`nudged` in `/data/daily_bootstrap_state.json`), under a lock.
  - The 07:00 cron sends it. The 5-minute `login_reminder_retry_tick` also sends it when that run was missed, from 07:00 to 08:30, while no fresh owner token is held, and never after the 08:00 bootstrap's deferral alert.
  - An alert the gateway refused is tried again on the next tick.
- `login_reminder_retry_tick` runs the first reminder in 07:00-08:30 and the second in 08:00-08:45. Its cron already covers hours 7-9 every 5 minutes, so there is no new job and no new setting.
- Messages only. There is no schema change, migration or `.env` edit. The evening review link and the 09:00 PROMPT are unchanged.

**Verification:**
- `tests/test_login_reminder.py`: 18 tests, 5 of them new. The Nov 11 replay boots at 07:18 and runs every tick from 07:20 to 08:45 with a restart at 07:30: the owner gets one nudge and the partner the 07:20 reminder and the 08:00 one.
- 2 assertions were updated: the owner's nudge is now once a day and is caught up after a missed 07:00.
- In a temporary worktree at `e0b2384e`, the 7 new or changed tests fail on the old code.
- Bootstrap, scheduler and nudge-text tests: 65 passed.
- Full suite: 6,357 passed, 4 skipped (11 min 52 s).
- Commit `fdaaa0b8`, pushed to `codex/production-correction-hedge-p0`. Not merged or deployed.

**Rollout and rollback:**
- Dev only until the owner merges and deploys.
- Rollback: redeploy `65677dc6`.
- The owner's lasting fix is outside the code: keep the PC on overnight, or boot it before about 06:50 on trading days. While it is off, the partner's early Kite login lands on a dead tunnel, and every reminder waits for the boot.

**Not done (owner's call):**
- A message at the 09:15 open when the watch is still off.
- An owner heads-up when the partner has not logged in by 09:00.

## November 10 - Deployed: Production `65677dc6` (PR #135, with PR #134's N09 coach)

**What was deployed:**
- The owner's word, Nov 10: "deploy that too in pro".
- PR #135 (`codex/production-correction-hedge-p0` at `439b3db7` → `evolve/smart-strategies`) was merged as `65677dc6`.
- The release carries:
  - the N09 coach and N09b owner heads-up (PR #134);
  - the N10 plan-stop fix;
  - the N09c research files and the N09 scorecard docs.
- The only runtime code is `python-engine`. There is no schema change, migration or `.env` edit.

**Backup** (`%USERPROFILE%\sentinel-operations\backups\20261110-pre-65677dc\`, after hours on a market holiday):
- **Quiescence:** autoheal and the three app services were stopped, and no Sentinel positions were open (read-only check).
- **Contents:** an inventory, `data.tar` (8.42 GB) and an integrity receipt: `INTEGRITY_VERIFIED_CONSISTENCY_UNPROVEN`, 11,884 files.
- **What went wrong:** the session's memory monitor stopped the tar's client shell. The tar container ran on and exited 0, and the verify step then ran in a detached container. This is written in the quiescence receipt.

**Deploy (runbook):**
- Fast-forward `d763aeeb` → `65677dc6`.
- Built node-gateway, python-engine and agent one at a time, with `SENTINEL_RELEASE_SHA` and `SENTINEL_BUILD_UTC=2026-11-10T16:56:53Z`.
- Recreated all three, then restarted nginx.
- `verify_deployment.py` exited 0. Receipt: `sentinel-operations\release-receipts\65677dc6….json`, all three at `65677dc6`.

**After:**
- All services healthy; nginx `/api/health` 200; autoheal started again.
- In the engine:
  - `PARTNER_WATCH_COACH_ENABLED` True;
  - `PARTNER_WATCH_OWNER_HEADSUP_ENABLED` True;
  - `SWING_MIN_WINDOWS` 3;
  - `partner_habits` `n09-habits-v1`.
- The gateway logged one `market_hours_holidays_fetch_error` at startup, because the engine was not listening yet. Its built-in calendar mirrors `market_calendar`, and `/holidays` answers now.

**Next:**
- **Nov 11 (step 5 of the runbook):** a next-session check of the 09:00 GAMEPLAN, the first plans (the futures stop until about 09:30), and NIFTY and SENSEX quotes, separately.
- **N09 scorecard:** forward window Nov 11 – Nov 25, judged after its 10th session.
- **Rollback:** redeploy `d763aeeb` by the same runbook. No migration needs undoing.

## November 10 - N10 partner plan stop: no "normal swing" from the two windows after the open (Dev)

**Problem (Production read-only, Nov 9):**
- **The trade.** At 09:27 the partner bought NIFTY 24750 CE, 4 lots at ₹248.01 (69% of their cash).
  - The PLAN said "Plan stop ₹138.15: one normal 5-minute swing (₹109.85) under your price", about −31% of their cash at that stop.
  - The Sentinel's own futures stop (1.5 ATR, NIFTY future 24,914) priced the option at ₹190.40. The swing rule widened it.
- **Why the swing was wrong.** `option_swing` takes the median of the complete 5-minute windows since the open. At 09:27 there were two, so the "median" was their average, and the first of the two was the open's own fall.
- **What it cost.**
  - The partner sold at ₹169.68 at 09:41, about −₹20.5k.
  - The ₹190.40 stop was crossed at 09:40:41. Had it filled near its trigger, the loss would have been about −₹15k.
  - Holding to ₹138.15 would probably have cost about −₹28.7k.
  - The partner's point, that following the Sentinel would have lost more, was right.
- **The same flaw at 09:28.** On NIFTY 25150 CE the plan said "swing as big as its price, no stop". The futures stop was ₹28.05, crossed at 09:40:06; the partner sold at ₹22.
- **History.** 7 of 389 plans since Oct 26 were bought 09:25–09:29 with a SWING or NONE stop. On their recorded quotes, the futures stop:
  - never touched the two winners (Nov 6);
  - was crossed before the partner's own lower exit on three losers (Oct 30 SENSEX 72000 PE, and both Nov 9 trades);
  - changes nothing on the other two.

**Change:**
- `partner_watch.option_swing` needs `SWING_MIN_WINDOWS = 3` complete 5-minute windows. It used to need 10 bars, which meant two windows.
- Before about 09:30 there is no swing, and the futures stop stands. Pre-buy checks and card plans use the same function.

**Contracts:**
- No setting, schema, migration or message-wording change.
- Only plans for buys in the first 15 minutes after the open change, plus options with fewer than 15 one-minute bars in the 30 minutes before the buy.

**Verification:**
- New test `test_no_swing_from_two_windows_after_the_open_the_futures_stop_stands`. Under the old rule it fails (stop ₹150 from a swing of ₹80).
- `tests/test_partner*.py`: 680 passed.
- Full suite: 6352 passed, 4 skipped (11 min 13 s).
- Atlas regenerated.

**Status:**
- Dev commit only.
- It reaches Production with the next merge and deploy, which need the owner's word. Production is at `d763aee`, and the Production branch at `4e2eb94`.
- Rollback: revert the commit.

## November 9 - N09c card-rule study: the partner's card failed its frozen test (research only)

**Question:** can the system help the partner earn, and where do their suggestions come from?
- **Sources (all in-house):**
  - **Buy cards:** `partner_orchestrator` → `fno_signal_scan` → `evaluate_fno_mom`, the shipped opening-range break, held to the index target, the index stop or 15:15.
  - **"🤖 Sentinel bought…":** the paper N11 book and the expiry book (`partner_sentinel`).
- **Forward, Production read-only:**
  - **Cards since Oct 1:** 9 of 18 at target.
  - **Partner trades in a live card's direction:** 62 trades, 48% won, against 33% for their other 271.
  - **N11 paper since Oct 27:** −₹7,650.
  - **Charges:** 47% of the partner's 10-session loss. Their trades lose before charges too.

**Study** (`docs/research/partner/2026-11-09-card-rule/`, freeze `c2b3adb5`, results `1e601a3b`):
- **Rule:** the card rule unchanged (index stop, sale at the index target, else the 15:10 flat), per lot on NIFTY 2024, 2025 and Jan–Oct 2026, against 20 random-entry books with the same exits.
- **Replay stack:** the current engine files. It reproduced the O30c `BASE|UNION_ADX` nets exactly.
- **Result: FAIL.**
  - Per year: 2024 +13,700, 2025 +2,168, 2026 −8,036.
  - At +₹200 a trade: −56,568. Without the best day: −4,841.
  - 322 trades, 34–40% won, wins about ₹2,800 a lot against losses about ₹1,650. That is about break-even.
  - The forward cards were a good month, not an edge.
- **Card exits against the book's exits:** better only in 2024.

**What follows:**
- The partner is not coached to lean on the card. The card-led watch (N09c-W) is not built.
- The card stays research-only and keeps counting forward.
- Jan–May 2022 was not read; it stays the N012 exam.

**Verification:** `test_lab_x.py` 5 passed; the January 2026 smoke checked exit reasons only.

**Status:** Dev commits only. No runtime, setting, migration, order or deployment change. Production stays at `d763aee`, and the Production branch at `4e2eb94`.

## November 9 - PR #134 merged to the Production branch as `4e2eb94` (not deployed)

- **Merged:** N09 (`6bd9c84`) and N09b (`26c55cd`), with the Nov 8 deploy record (`1904a28`), went into `evolve/smart-strategies` by PR #134, on the owner's word: "commit the code and merge in prod remote branch".
- **Not deployed:** Production's working copy is still at `d763aee`. Nothing was pulled, built or restarted. The owner will say when to deploy, then the usual runbook runs (backup, fast-forward, build one service at a time, recreate, nginx restart, `verify_deployment.py`).
- **On deployment:**
  - Write the forward session dates into `docs/research/partner/2026-11-09-n09-coach/SCORECARD.md` first.
  - Check that `PARTNER_WATCH_COACH_ENABLED` and `PARTNER_WATCH_OWNER_HEADSUP_ENABLED` read true in the engine.

## November 9 - N09b owner heads-up; N09 goes to the Production branch (merge only, not deployed)

**Behaviour** (`PARTNER_WATCH_OWNER_HEADSUP_ENABLED`, default true; conftest sets it false):
- **Trigger:** `partner_watch._owner_headsup`, beside the tick, sends at most once a day to the owner's own chat through `operator_alert.notify_operator` (event `partner_headsup`). It fires when `losing_run` reaches `HEADSUP_RUN` (4), or when the day's loss passes `HEADSUP_DAY_SHARE` (20%) of the cash.
- **Text:** counts and times only, no money figures. The owner said on Nov 9: "don't report me the number".
- **Once a day:** the day is marked in `partner_watch_state` as `headsup:{day}` only after the gateway takes the message, so a restart does not send a second one. A failed send is tried again 5 minutes later.
- **The partner's messages are unchanged.**

**Why:**
- **What happened:** on Nov 9 the owner heard only when the partner called, hours in. After the owner's call the buying slowed from about 11 an hour to 5, sizes fell to 4–7% of the cash, and the pre-buy check was used (12:24).
- **The owner's words:** "keep a heads up to me, though I doubt every time I can help it's important".

**Verification:**
- `tests/test_partner_coach_n09.py`: 18 passed, covering the heads-up after the 4th loss once a day and over a restart, the deep-day reason, and a retry after a failed send.
- Full suite: 6,351 passed, 4 skipped (11 min 46 s).

**Release:** on the owner's word ("commit the code and merge in prod remote branch ... just the deployment in local keep that waiting"), N09 and N09b go to `evolve/smart-strategies` by pull request. Production's working copy is not pulled, built or restarted. Deployment waits for the owner. Rollback: `PARTNER_WATCH_COACH_ENABLED=false` and `PARTNER_WATCH_OWNER_HEADSUP_ENABLED=false`.

## November 9 - N09 partner coach: a plan before the open, the partner's own rule, a losing run with something to wait for (Dev only)

**Why:**
- **What happened:** on Nov 9 the partner made 31 buys between 09:15 and 12:04, and 25 of the 30 that closed lost. By noon the watch had sent 59 messages, mostly six-to-eight-line PLANs after each buy, plus six identical DAY updates. The 09:50 plan came after 11 trades and said "scalp only".
- **Their record** (Production, read-only, 10 sessions from Oct 27): mornings ended down on 8. Trades closed within 2 minutes won 14% (n=35); trades held 15–60 minutes won 49% (n=104).
- **The owner:** "help them grow almost every day ... not just a caution machine".
- The study is `docs/research/partner/2026-11-09-n09-coach/PLAN.md`.

**Behaviour** (`PARTNER_WATCH_COACH_ENABLED`, default true; false gives N08):
- **GAMEPLAN** (`partner_watch.send_gameplan`, key `gameplan:{day}`, once a day). It is sent from the 09:00 `partner_watch_prompt` job, logged in or not. A login before 11:00 or the first ticks send it if that was missed.
  - It has the expiry line (today's instrument book only) and `partner_habits.record_line`. The record line obeys a frozen sample: at least 5 sessions and 15 trades in each hold bucket.
  - It carries buttons `watch:rule:YYYYMMDD:{T3,S10,BOTH,NONE}` (`handle_button` → `_tap_rule`, confirmed with `rule_set:`). Typed `rule 3`, `rule 10%`, `rule 3 10%` and `rule none` work the same (`parse_rule`). The rule is kept in `partner_watch_state` as `rule:{day}`.
- **RULE:** said once at the Nth buy before 10:00 (`rule:{day}:trades`), and once when the day's result reaches the chosen share of cash (`rule:{day}:stop`). Nothing is blocked.
- **PLAN:** `short_plan_text`, four lines at most:
  - When nothing protects the trade and the price is fresh, the SL action and the loss are one line.
  - At most one warning (`_plan_warning`), in this order: the card; at least 2× the trade just lost (`_after_loss.last_value`, rounded down); much over the usual share; minutes after a loss.
  - The full `plan_text` is kept as `plan_long:{day}`; `more` or `details` sends it (MORE).
- **DAY:** loss steps are told only at `COACH_DAY_STEPS` (2, 4, 6 = 20/40/60% of cash), with `short_day_text`. Give-back and profit-floor messages are unchanged.
- **STREAK** (built at send):
  - `losing_run` and `streak_size` decide it: told at 2 losses in a row, and at 4 only 10+ minutes after the 2nd (`STREAK_GAP`). The key is `streak:{day}:{first}:{k}`.
  - It shows the last 30 minutes of 5-minute bars of that index's future (`five_minute_range`, via `Market.candles`, 1.5 s timeout) and the hold record.
  - It arms `break:{day}:{underlying}`. It is not sent once a win has followed.
- **BREAK:**
  - Checked by `_check_breaks` beside the tick, once every 5-minute boundary plus 5 s.
  - It fires once, on the first completed close outside the armed range, and only when the STREAK that promised it was sent; if that STREAK expired or was superseded, the arm becomes UNSENT.
  - It expires at 15:15.
- **GOOD:** once a day (`good:{day}`), the first trade closed in profit after 15 minutes or more (`first_good_hold`, `good_text`). It adds their 15–60 minute win rate when the record supports it.
- **Evening:** `partner_coach.habit_lines` is appended to the coach note:
  - the day's habits and the best trade;
  - one thing for tomorrow (`partner_habits.costliest`, ties broken by the fixed `TAGS` order);
  - on the week's last session, this week against last.
- **Wording:**
  - The brief now says "expiry today: time value melts fast" (was "scalp only") and "premium rich (options cost more than usual)" (was "take profits quickly").
  - With the coach on, WATCH_ON uses `WATCH_ON_COACH_TEXT`.
- **Unchanged:** LOWERED, ADDED, REFUSED, the protection messages, the Sentinel's own trades and the cards. There is no new scheduler job, no migration and no order path.

**Measured on Nov 9's stored messages** (to 12:05):
- PLAN dropped from 6.6 to 3.8 lines on average (−41% text, before the one-line common case).
- DAY dropped from 6 messages to 3.
- 7 losing-run messages are added, with at most one break each. In total, text falls by about a fifth.

**Scorecard** (frozen, `docs/research/partner/2026-11-09-n09-coach/SCORECARD.md`): the 10-session baseline against the first 10 Production sessions with N09.
- N09 counts as changing the habits if at least 4 of 6 habit measures move 20% or more the better way.
- It makes no profit claim.
- Nov 9's baseline row is read again after its close.

**Verification:**
- `tests/test_partner_coach_n09.py`: 16 passed.
- The existing partner suites pass with the coach off (conftest sets it false, as for `PARTNER_SENTINEL_ADVICE_ENABLED`).
- Full suite: 6,348 passed, 4 skipped (11 min 42 s), run before the GOOD message was added. The 387 partner tests then passed on the final code.
- Atlas: 308 modules.

**Status and rollback:** Dev only (this commit, on `codex/production-correction-hedge-p0`); deploying needs the owner's word. Roll back with `PARTNER_WATCH_COACH_ENABLED=false`.

**Checks after deploying N09:**
- 09:00: one GAMEPLAN with four buttons. A tap answers with the "✅ Today's rule" line.
- `rule 3` and `more` answer in the chat.
- STREAK, BREAK, RULE and GOOD rows appear in `partner_watch_messages`.
- `partner_watch_state` holds the keys `rule:`, `break:` and `plan_long:`.
- Rollback: `PARTNER_WATCH_COACH_ENABLED=false`.

## November 8 (night) - Production deployed at `d763aee` (PR #133, owner: "deploy in prod")

**Deployed:** the whole Dev branch, merged by PR #133 as `d763aee` into evolve/smart-strategies. Production was at `398d44a`. It contains:
- the N08 partner fixes C1–C4 and L1;
- the N012-A trend lock on paper N11 (`FNO_TREND_LOCK_ENABLED` true);
- the Nov 5 partner profit protection (on by default);
- the E03.2 dated-contract fix;
- the penny forward auction book with its clock fixes. Smart auction entries are off, and Classic MIS/CNC new entries are off (penny is paper; `PENNY_LIVE_TRADING` false);
- the Momentum M01 breakout paper shadow (`MOMENTUM_ORB_SHADOW_ENABLED` true). Momentum entries are unchanged.

**Procedure** (runbooks):
- **Read-only pre-check:** no open positions, no open F&O positions, all services healthy.
- **Backup:** autoheal paused and the app trio stopped. Volume `production_trading-sentinel_trading_data`: 11,591 files, 8.23 GB.
  - Inventory, tar and verify went into `%USERPROFILE%\sentinel-operations\backups\20261108-pre-d763aee\`.
  - Result: `INTEGRITY_VERIFIED_CONSISTENCY_UNPROVEN`; 14 of 14 SQLite `integrity_check` ok.
  - The quiescence receipt is kept in the same folder.
- **Release:** fast-forward to `d763aee`, then each service built one at a time with `SENTINEL_RELEASE_SHA`/`SENTINEL_BUILD_UTC`. Then `up -d --no-deps --force-recreate`, nginx restarted and autoheal resumed.
- **Verification:** all healthy after 30 s. `scripts/verify_deployment.py` passed, with the receipt in `%USERPROFILE%\sentinel-operations\release-receipts\d763aee...json`.

**After the deploy:**
- **Effective switches:**
  - `OWNER_LIVE_ENTRY_HALT` true;
  - `FNO_LIVE_TEST_ENABLED` false;
  - `PENNY_LIVE_TRADING` false;
  - `FNO_N012_FORWARD_EVIDENCE` false;
  - `MOMENTUM_SELECTIVE_ENTRY_ENABLED` true.
- **Jobs registered:** `momentum_orb_shadow` and the five `penny_auction_*` jobs.
- **Health:** no startup errors; nginx 200.
- **Next sessions:** Mon Nov 9 trades; Tue Nov 10 is a holiday.

**Rollback:** revert `d763aee` through GitHub and redeploy, or use the switches above. The data backup is in the folder above.

## November 8 - Momentum M01 breakout shadow

- **Verify:**
  - `pytest tests/test_momentum_orb_shadow.py` (5 checks, including parity with the research lab).
  - The momentum, scheduler, surface and route group: 409 passed. The full engine suite: 6,333 passed, 4 skipped, exit 0.
  - Research: `python runtime_parity.py` in the study folder (0 mismatched sessions over 200).
- **Config:** new `MOMENTUM_ORB_SHADOW_ENABLED` (default true). New job `momentum_orb_shadow` at 15:05 Mon–Fri. New store `<DB_PATH>.momentum-orb-shadow.db`. No schema change to existing stores.
- **Rollout:** after the first session, check that `/experiments/momentum` returns `orb_shadow.status=observed` with `sessions: 1`.
- **Rollback:** set `MOMENTUM_ORB_SHADOW_ENABLED=false`, or revert the commit. The store can stay.

## November 8 - Penny clock follow-up checks

[Verification](research/penny/2026-11-08-clock-fix-review/verification.json):
43 direct and 1,065 affected checks passed, one skipped, no source drift.
Do not call the parent full suite a current-source result. Atlas 306 modules.
Check missing-plus-later-closed decisions keep complete P&L null and that OPEN
positions retain cash. Smart forward entry flag defaults false; observation
continues. No old-store schema migration, real order, push or deployment.
Preserve owner bytes and prior research. Actual 15:51/auction receipts and
verified pre-open price semantics remain required for forward qualification.

## November 8 - Penny auction forward clock fixes

- **Verify:**
  - `pytest tests/test_penny_auction_forward.py`: 35 checks. The 7 new ones fail on `6af2f08` and pass now.
  - The penny, overnight, Smart, scheduler and surface group: 1,290 passed, 1 skipped.
- **Config:** nothing new. Store rows can be `NO_EVIDENCE`, and old `UNRESOLVED` rows read the same way.
- **API:** `comparison()` adds `no_evidence`, `refused`, `paired_smart.no_evidence_pairs` and `smart_preopen_price`. `complete_modeled_net` is null until a decision has closed.
- **Rollback:** revert the commit. `PENNY_AUCTION_FORWARD_ENABLED=false` stops collection.

## November 8 - Penny auction forward and Classic retirement verification

Check the [report and commands](research/penny/2026-11-08-auction-forward/REPORT.md),
tested-source hashes, full-suite exit and five additive scheduler jobs. New
PENNY_AUCTION_FORWARD_ENABLED defaults true and creates only a sibling paper
store. False stops collection without erasing evidence. Classic MIS/CNC entry
switches default false; test restores are explicit, existing exits unchanged.
No old-store migration or dependency change. API reads stay authenticated and
read-only. Cash/quantity/clock/carry tests do not qualify profitability or fills.
Dev only, no push/deployment or Production edit by this task. Preserve prior
uncommitted Smart/Classic reports and the owner's original documentation bytes.

## November 8 - N012-A trend lock (paper) and N08-C4

- **Verify:**
  - `pytest tests/test_fno_trend_lock.py` (22 checks, including research parity and the exit loop), `tests/test_nov06_partner_fixes.py` (14) and the F&O and partner groups (828 and 675 passed).
  - Research: `docs/research/simulation/2026-11-08-fno-n012-a2` (`N12_YEAR=<w> python n012a2.py`, then `python score.py`).
- **Config:** new settings `FNO_TREND_LOCK_ENABLED` (default true), `FNO_TREND_LOCK_SUPPORT_KEEP` 0.35, `FNO_TREND_LOCK_ADVERSE_KEEP` 0.65 and `FNO_TREND_LOCK_TRAIL_KEEP` 0.60. No schema change.
- **Rollout:** on the first session, check that N11 paper exits still record `profit_lock` / stop reasons and that no `FNO_LIVE` position's parameters changed.
- **Rollback:** set `FNO_TREND_LOCK_ENABLED=false` in `.env` and recreate the engine, or revert the commit.

## November 6 - N08 partner fixes

- **Verify:** `pytest tests/test_nov06_partner_fixes.py` (14 checks) and the partner group.
- **Rollout:** merge through GitHub. On the first card day, check `partner_watch_plan_versions` for `stop_basis` CARD on a card buy, and `partner_advisory_updates` for `partner_holds_none` rows.
- **Rollback:** revert the commit.
- **Status:** Dev only; Production `398d44a` is unchanged.

## November 6 opening-drive storage

Verify the single-transaction rollback test and matching NIFTY and SENSEX histories. The existing schema and cache are retained. The local benchmark covers cold SQLite persistence. See [evidence](research/simulation/2026-11-05-fno-n12/OPENING_DRIVE_BATCH.md).

## November 5 regular F&O held-spread evidence

Confirm the [scope and verification record](research/simulation/2026-11-05-fno-n12/FORWARD_SPREAD_EVIDENCE.md). Seven focused files passed 125 tests, including the synthetic three-lot clock and cash reconciliation. The atlas indexes 304 modules. The recorder is disabled by default. Dev only, with no migration, deployment or order authority. Production was read-only at `398d44ad`. Keep the November 5 spread exit counterfactual unavailable and treat any future scored run as a separate frozen study.

## November 5 multi-lot spread replay verification

The defined-risk exit research verifier now prices fees using each exact bound leg’s full quantity. The three-lot November 5 paper row exposed the mismatch with the operational cost calculation. The focused verifier, spread book and sizing suite passed 38 tests. Preserve the first study and bind a new manifest before comparing historical exits. See [research correction](research/simulation/2026-11-05-fno-n12/ROUND11_COST_FIX.md). No runtime caller, configuration, migration, authority or deployment change.

## November 5 N012 evidence handoff

Verify the [frozen N012 inputs and per-round results](research/simulation/2026-11-05-fno-n12/CHECKPOINT.md), the two wallet scopes and November 5 evidence receipt before continuing. Track rejected, incomplete and unseen windows separately. Confirm source, configuration and schema have no runtime change. Record exact Git identity and test results in the next checkpoint before choosing a forward candidate.

## November 5 E03.2 dated-contract fix and refusal evidence

The expiry trend book now uses the instrument master's Contract.name in contract selection and the pending fill. The old field raised AttributeError on the replay's first qualifying setup. The tests now use real Contract records for Nifty and Sensex. E03.2 stores per-session signal, contract and pending-fill counts in its existing state and reports passed signals and paper plans in its no-trade summary.

The November 5 Sensex control had no qualifying setup and no paper ticket. The code defect is separate from that day's signal refusal. The trend-exit, banking, sizing and breakout variants remain research. See `docs/research/simulation/2026-11-05-fno-expiry-followup/PLAN.md`.

The expiry suite passed 111 checks. Dev only. No new schema, configuration, schedule or trade authority. Roll back the code through GitHub if needed. The previous reader tolerates the extra state keys. Forward qualification remains open.

## November 5 - N07 partner profit protection (Dev only)

`docs/PARTNER_PROFIT_PROTECTION_PLAN.md` records the observed giveback,
implementation, tests and rollout boundary. After material booked profit,
show a suggested 90% floor and accept `protect AMOUNT` / `protect auto` for
the current session. Include held and proposed plan losses in CHECK, and
brief advice on PLAN/ADDED when risk threatens the floor or the relevant
futures trend is adverse. Completed five-minute structure plus a fresh
trade supports a directional reading. Missing evidence stays unverified.
The active floor replaces overlapping giveback steps. Fresh full-depth
marks can trigger it while positions are open. Existing loss alerts remain.
Advice only. Rollback `PARTNER_WATCH_PROFIT_PROTECTION_ENABLED=false`.
Existing watch state/outbox, no schema change or new scheduler job.
Final partner/surface group 665 passed, exit 0. Atlas 304 modules. Production
398d44a assessed read-only. Local Dev commit, no push or deployment.

## November 4 night - Rollout receipt (Production 398d44a, PR #132)

- The owner's word: "deploy". PR #132 merged `67f42a3` (N06c), the auditor's review docs `78f0fad` and the
  last receipt, as `398d44a`, at 16:58 UTC (22:28 IST).
- **Before merge:** the whole engine suite on a clean checkout of `67f42a3`: 3,199 + 3,036 passed, 4 skipped,
  `pytest_exit=0` each. No gateway, agent or compose changes.
- **Deploy:** Production fast-forwarded and the release stamped. python-engine, node-gateway and agent were built
  one at a time and recreated; nginx restarted. `.env` untouched. No full data backup, as before.
- **Verification:** `scripts/verify_deployment.py` exit 0, verified_at 2026-11-04T17:12:03Z. Local and public
  `/api/health` 200. No error lines in the engine log since start. In the image: `broken_text`,
  `infer_underlying`, `QUIET_GONE`; no `quiet_keyboard`; `PARTNER_WATCH_BROKEN_ENABLED` defaults true, with no
  `.env` override.
- [ ] Nov 5, read-only:
  - the watch-on message is two lines plus the records and the SENSEX expiry line;
  - no PLAN or NO_STOP carries a button;
  - a bare "76700 ce" is answered as a check;
  - any BROKEN row was sent once a trade, with its choices;
  - no SENTINEL buy for a trade already closed;
  - no `partner_sentinel_*_failed` lines in the engine log.

## November 4 night - N06c: no Quiet, short messages, choices in rupees, BROKEN, the check by the option alone (Dev only)

Owner, after the audit of N06/N06b:
- "remove the quiet today button itself and the explaination thing";
- "long long paragraph with market on reading is impossible: if with concrete the explaination is consice and
  direct its good else" drop it;
- build the auditor's ideas only where they help the partner, with "absolute correctness and precision".

Doc: `docs/PARTNER_SENTINEL_ADVICE_N06.md`, section "What the partner now gets (N06c)".

- **Quiet is gone:**
  - no button, no muting, no SIZE message;
  - a tap on an old button is answered `QUIET_GONE` and changes nothing;
  - `watch_status` quiet is always False.
- **The option alone is a check:** "76700 ce", "sensex 76700ce 120 2 lots" (`parse_check`; any other word: not a
  check). Without an index, `infer_underlying` takes the one whose nearest expiry lists the strike.
- **`size_line`:** the loss at the plan stop for 1 and 2 lots, each with its own charges, and the Sentinel's 2%.
- **Records** join their warning lines (`record_tail`).
- **The PLAN is shorter:** no facts line, a shorter SWING stop line, no "fast fall" sentence. The watch-on text is
  two lines.
- **BROKEN (new kind):**
  - once a trade, the first fresh read under the plan stop after one over it, from 120 s past the buy;
  - only when no stop of the partner's own rests at or over the plan stop;
  - it says what selling all and half (whole lots) gives against the bids, "or hold: your call";
  - switch `PARTNER_WATCH_BROKEN_ENABLED` (default true).
- **The Sentinel's trades:** a buy only while open and at most 2 min old (the audit's closed-trade case, fixed and
  tested); four short lines.
- **Tests:** test_partner_sentinel 16; partner 280; the whole suite 3,199 + 3,036 passed, 4 skipped,
  `pytest_exit=0` each. Not deployed: the owner will have it checked first.

## November 4 - Partner assistance review (read-only, no runtime changes)

Report: `docs/research/partner/2026-11-04-assistance-review/REPORT.md`;
plan/verification/results/source receipts in the same folder. N06/N06b is
now in Production18ed87d (after today's session), runtime source matches8a0c37e.
Today29 trips/-51869.02 modeled net,74 delivered watch messages. Seen-data
one-lot arithmetic from10:21 estimates about-21118; no compliance/fill/profit
proof; late reduction sacrifices recovery. Review identifies unmuted optional
feed and a reproduced already-closed paper-entry relay; fixes remain proposed.
Keep partner control, concise current alternatives and forward benefit checks.
No order/send/config/restart/deploy, and no partner runtime source changed.
Owner edits and independent Penny work preserved; no push by this review.

## November 4 - Rollout receipt (Production 18ed87d, PR #131)

- The owner's order: "commit push all and deploy ... go deploy it all". PR #131 merged the whole Dev branch at
  `8a0c37e` (44 commits) as `18ed87d` at 14:21 UTC (19:51 IST). It carries:
  - N06 and N06b partner advice;
  - the other agent's committed penny and EDGE work: overnight v2/v3 shadows, the post-close probe, Smart V3 and
    Classic shadows, research freezes.
  - Their uncommitted files were not shipped.
- **Before merge:** the whole engine suite on a clean checkout of `8a0c37e`: 3,196 + 3,036 passed, 4 skipped,
  `pytest_exit=0` each. No gateway, agent or compose changes.
- **Deploy:** Production fast-forwarded and the release stamped. python-engine, node-gateway and agent were built
  one at a time and recreated; nginx restarted. `.env` untouched. No full data backup, as on earlier deploys.
- **Verification:** `scripts/verify_deployment.py` exit 0, verified_at 2026-11-04T14:29:44Z, receipt in
  `sentinel-operations/release-receipts/`. Local and public `/api/health` 200. No error lines in the engine log
  since start. `partner_sentinel.py` is in the image and `PARTNER_SENTINEL_ADVICE_ENABLED` defaults true, with no
  `.env` override.
- [ ] Nov 5 (SENSEX expiry), read-only:
  - the partner's watch-on message carries their two records and the SENSEX expiry line;
  - PLAN messages carry the 📏 size line;
  - any SENTINEL / SENTINEL_EXIT rows were sent;
  - no `partner_sentinel_*_failed` lines in the engine log.

## November 4 - N06b: partner size advice with freedom; the full Dev branch goes to Production (owner's order)

Owner: "add what you think is best honestly don't do extreme conservative we need them to have freedom ... commit
push all and deploy ... go deploy it all".

- `partner_sentinel.size_line` leads with the partner's own usual size (`usual_lots`: their usual share of cash
  at this price) and its loss at the plan stop. The Sentinel's 2% rule follows as a reference ("would take N lots"
  or "less than one lot here"); never "none" or "one lot at most".
- `follow_line` (the Sentinel's own trades) gives each lot's loss at its stop and the lots its rule would take.
- Not added: a "big move is N times more likely" line. In `docs/research/partner/2026-11-04-predictability/` its
  out-of-sample AUC is 0.60-0.82, but for an option buyer it cuts both ways. It is unscored forward, so it waits
  for a frozen forward check.
- Tests: `tests/test_partner_sentinel.py` and the partner tests, 208 passed.
- Rollout: the owner ordered the whole Dev branch deployed, including the other agent's committed penny and EDGE
  work. Their uncommitted files are not shipped.

## November 4 - Smart/Classic enrichment: smart-only-identity-and-readonly-morning-evidence (Dev only)

Study/status: `docs/research/penny/2026-11-04-smart-classic-enrichment/STATUS.md`.
Plan: `docs/research/penny/2026-11-04-smart-classic-enrichment/PLAN.md`.
Owner requests Smart improvements and Classic MIS/CNC retirement verdicts.
Preserve V3, overnight modules, old results and owner bytes. All old exams
are seen; new minute names are cross-name checks, not chronological holdouts.
Cash/carry/clock/fee audits and all failures retained; no profit qualification
from tests. No order, push/deployment, retirement or Production edit.

## November 4 - N06 partner advice (pushed, not deployed)

Commit identity: Dev `01671c3`; release branch `codex/n06-partner-advice` `52ef015` (Production `5e30ce0` plus N06 only). Both pushed. Whole suite on the release branch: 3,249 + 2,891 passed, 4 skipped, `pytest_exit=0` each. The PR was not opened (the agent's permission check refused it); not merged, not deployed.

- [ ] On the owner's merge and deploy: Production engine image carries `partner_sentinel.py`; `PARTNER_SENTINEL_ADVICE_ENABLED` true by default.
- [ ] First live day, read-only: the watch-on message carries the partner's two records and the expiry line on an expiry day; PLAN messages carry "📏 The Sentinel's size"; any SENTINEL / SENTINEL_EXIT rows in `partner_watch_messages` were sent, with no `partner_sentinel_*_failed` in the engine log.
- [ ] After a week: score buys at or under the Sentinel's size against bigger ones with `partner_watch_score` (no tuning on seen days).

## November 4 - Smart/Classic enrichment: freeze-nse-identity-correction-and-final-cross-name-check (Dev only)

Study/status: `docs/research/penny/2026-11-04-smart-classic-enrichment/STATUS.md`.
Plan: `docs/research/penny/2026-11-04-smart-classic-enrichment/PLAN.md`.
Owner requests Smart improvements and Classic MIS/CNC retirement verdicts.
Preserve V3, overnight modules, old results and owner bytes. All old exams
are seen; new minute names are cross-name checks, not chronological holdouts.
Cash/carry/clock/fee audits and all failures retained; no profit qualification
from tests. No order, push/deployment, retirement or Production edit.

## November 4 - Smart/Classic enrichment: freeze-smart-morning-exits-and-isolate-atlas-slice (Dev only)

Study/status: `docs/research/penny/2026-11-04-smart-classic-enrichment/STATUS.md`.
Plan: `docs/research/penny/2026-11-04-smart-classic-enrichment/PLAN.md`.
Owner requests Smart improvements and Classic MIS/CNC retirement verdicts.
Preserve V3, overnight modules, old results and owner bytes. All old exams
are seen; new minute names are cross-name checks, not chronological holdouts.
Cash/carry/clock/fee audits and all failures retained; no profit qualification
from tests. No order, push/deployment, retirement or Production edit.

## November 4 - Smart/Classic enrichment: freeze-second-round-after-loss-and-carry-audit (Dev only)

Study/status: `docs/research/penny/2026-11-04-smart-classic-enrichment/STATUS.md`.
Plan: `docs/research/penny/2026-11-04-smart-classic-enrichment/PLAN.md`.
Owner requests Smart improvements and Classic MIS/CNC retirement verdicts.
Preserve V3, overnight modules, old results and owner bytes. All old exams
are seen; new minute names are cross-name checks, not chronological holdouts.
Cash/carry/clock/fee audits and all failures retained; no profit qualification
from tests. No order, push/deployment, retirement or Production edit.

## November 4 - Smart/Classic enrichment: freeze-corrected-carry-slots-before-first-score (Dev only)

Study/status: `docs/research/penny/2026-11-04-smart-classic-enrichment/STATUS.md`.
Plan: `docs/research/penny/2026-11-04-smart-classic-enrichment/PLAN.md`.
Owner requests Smart improvements and Classic MIS/CNC retirement verdicts.
Preserve V3, overnight modules, old results and owner bytes. All old exams
are seen; new minute names are cross-name checks, not chronological holdouts.
Cash/carry/clock/fee audits and all failures retained; no profit qualification
from tests. No order, push/deployment, retirement or Production edit.

## November 4 - Smart/Classic enrichment: freeze-smart-classic-first-round-and-mechanics (Dev only)

Study/status: `docs/research/penny/2026-11-04-smart-classic-enrichment/STATUS.md`.
Plan: `docs/research/penny/2026-11-04-smart-classic-enrichment/PLAN.md`.
Owner requests Smart improvements and Classic MIS/CNC retirement verdicts.
Preserve V3, overnight modules, old results and owner bytes. All old exams
are seen; new minute names are cross-name checks, not chronological holdouts.
Cash/carry/clock/fee audits and all failures retained; no profit qualification
from tests. No order, push/deployment, retirement or Production edit.

## November 4 - Smart/Classic enrichment: freeze-smart-classic-plan-and-new-minute-names (Dev only)

Study/status: `docs/research/penny/2026-11-04-smart-classic-enrichment/STATUS.md`.
Plan: `docs/research/penny/2026-11-04-smart-classic-enrichment/PLAN.md`.
Owner requests Smart improvements and Classic MIS/CNC retirement verdicts.
Preserve V3, overnight modules, old results and owner bytes. All old exams
are seen; new minute names are cross-name checks, not chronological holdouts.
Cash/carry/clock/fee audits and all failures retained; no profit qualification
from tests. No order, push/deployment, retirement or Production edit.

## November 4 - Smart V3: commit identity bac0add (Dev only)

Smart V3 implementation commit `bac0add` (research commits 1bfd7ee, 254cb1b, fca4623 [exam frozen],
2924b1a [exam opened once, PASS]). Full suite on that source: 6,192 passed, 4 skipped, 0 failed (661 s,
exit 0); an earlier run caught the three new cron handlers without their own trading-day gate (fixed
before commit). Atlas regenerated and consistent with HEAD (299 modules). Dev only: branch
codex/production-correction-hedge-p0 not pushed, not deployed; Production unchanged. New settings
PENNY_SMART_V3_ENABLED (default true, paper only) and PENNY_SMART_V3_BANKROLL (2000); new sibling
store, no migration of existing stores. Owner calls: push/PR to evolve/smart-strategies, deploy,
retiring Classic MIS/CNC, any real auction order.

## November 4 - Penny intraday: Smart V3 (opening-auction reversal) paper book; Classic MIS/CNC diagnostics (Dev only)

Study: `docs/research/penny/2026-11-04-intraday/` (PLAN.md, REPORT.md). Owner asked for Smart, then
the other two Penny modules (Classic MIS, Classic CNC). Findings: penny stocks drift down by day
(-0.5% open to close, every year 2010-2026); names up 2% by 10:30 lose 0.49% more by 15:00, which is
what Smart V1/V2 and the Classic breakout buy. The opening auction overshoots: a name opening >= 2%
below the previous close recovers +1.1% to +2.9% to the close (every year; Kite official prices
agree), mostly between the auction print and the first minutes. Smart V3 = buy that name in the
pre-open auction, sell at the official close, one ticket on Rs 2,000, deepest gap first, thin
auctions skipped. Sealed Jan-Jul 2026 Kite-minute check (89 names, opened once) PASSED all six
frozen checks: capped +2,936 (104 closes, 6 of 7 months), 15:15 exit +2,603, vs Smart V1 -1,117
and V2 -802 on the same names and days; without 7 commodity ETFs +2,328. Classic MIS breakout:
-0.13% / +0.09% a trade before costs (no edge); Classic CNC RSI(2): 60 signals in 16 years,
-0.25% over three days (no edge). Jan-Jul 2026 Kite minutes are now seen.
Runtime (paper only): new `penny_smart_v3.py` (PEN_SMART_V3), store `<DB_PATH>.penny-smart-v3.db`,
variants SV3_PREOPEN (09:07 pre-open quote decision, limit 1% above the indicative price) and SV3_REF
(decided on the official open at 09:16, reference), each on its own Rs 2,000 book. Jobs
`penny_smart_v3_preopen` 09:07, `penny_smart_v3_open` 09:16 (settle at the previous session's
official close, or a lower-circuit lock at today's open with delivery charges; record first-minute
volumes; fill at the official open, at most 10% of the volume by ~09:16), `penny_smart_v3_bid` 15:15
(best bid, day low, lower circuit). Same Penny universe as V1/V2, EQ series only.
`GET /experiments/penny-smart-v3`. Settings PENNY_SMART_V3_ENABLED (default true; rollback false)
and PENNY_SMART_V3_BANKROLL (2000). Classic shadow `penny_shadow.PEN_AFTERNOON` (breakouts from
13:00; paper, forward evidence only). V1, V2, Classic rules, EDGE, ledger unchanged; no orders,
Breeze or Production access; no schema change outside the new sibling store.
Parity: runtime selection = research picks on 198 sessions, 0 mismatches (`results/parity.json`).
Next: after 20+ SV3_PREOPEN closes compare with V1/V2 on the same sessions; check
`preopen.indicative_moved` (if 0, the 09:07 quote cannot see the auction), `at_1515_bid`, refusals.
Classic MIS/CNC retirement and any real auction order are the owner's calls.

## November 4 - Overnight v3: commit identity ca2d9b3 (Dev only)

ON_V3 implementation commit `ca2d9b3` (research commits d05a2ca, b57a603, 4455793, 601c140,
f28993f). Full suite on that source: 6,182 passed, 4 skipped, exit 0. Atlas regenerated and
consistent with HEAD (298 modules). Dev only: branch codex/production-correction-hedge-p0 not
pushed (25 local commits, including the other agents' e0ad826 and enrichment chains), not deployed;
Production unchanged. New flag EDGE_OVERNIGHT_V3_SHADOW_ENABLED defaults true (paper shadow only);
no migration. Owner calls: push/PR to evolve/smart-strategies, deploy, any real post-close order test.

## November 4 - Overnight v3: ON_V3 paper shadow and sealed 2011-14 check (Dev only)

Study: `docs/research/penny/2026-11-04-overnight-v3/` (PLAN.md, REPORT.md; simulator `v3sim.py`
reproduces the enrichment V2 within Rs 3). Fixed Rs 25k, post-close entry, auction exit.
Findings: the enrichment cost route needs a +36 bp regular sleeve; Production's forward record has
15:20 fills ~1.35% above the official close, at which it returns to V2. Selling at the 09:17 bid
instead of the pre-open auction loses. Ranking inside the pool moves results a few percent.
V2_HI_F3N (V2 + 20-day-high picks first + F3 fillers for empty slots) made +10-18% at full fills
in all five periods, but the sealed 2011-14 check (built after the freeze, opened once) FAILED:
worse at 50% winner denial (16.4k vs 21.2k), drawdown 1.59x V2. 2010-14 Yahoo is now seen.
Runtime (paper only): new shadow ON_V3 in `edge_overnight_paper.py` = ON_V2 rules + hi_first +
filler="F3" (`overnight_features`, `filler_rule`, `filler_picks`, `FillerPick`; one re-quote of
at most 10 fillers, one per company, before the decision clock, which moves the book's decision
about a second later; ENTRY receipt `v3_inputs`). OvernightShadow gains
`hi_first`/`filler` (configs in GET /experiments/edge-overnight show them). ON_V2's night screen
uses a shared helper with identical output. Filler parity vs research: 0 rule mismatches in 5,912
stock-days (`results/filler-parity.json`). Flag EDGE_OVERNIGHT_V3_SHADOW_ENABLED (default true;
rollback false, open legs still close). Book, ON_V2, Oct 21 shadows, probe, evidence path
unchanged. No orders, Breeze or Production access; no schema change.
Verification: focused 102 passed; full suite 6,182 passed, 4 skipped, exit 0 (688 s) on this
commit's source. Dev only: not pushed, not deployed; Production unchanged.
Next: after 20+ ON_V3 closes compare ON_V3 vs ON_V2 on the same nights with
postclose_probe.covers_ticket_share; a real post-close order test is the owner's call.

## November 4 - Overnight enrichment: finalize-enrichment-verdict-and-verification (Dev only)

Study/status: `docs/research/penny/2026-11-04-overnight-enrichment/STATUS.md`.
Current plan: `docs/research/penny/2026-11-04-overnight-enrichment/PLAN.md`.
Fixed Rs25k; immutable round/exam freezes, full failures and coverage.
Preserve V2/book/old shadows, owner changes and reserved history.
Research route is conditional, not qualified or added to any P&L book.
New overnight_execution_evidence.py archives actual entry inputs and
collects 15:49/15:51/16:03 capacity snapshots; GET comparison adds
execution_evidence. Actual fills remain UNKNOWN. Separate sibling store.
EDGE_OVERNIGHT_EXECUTION_EVIDENCE_ENABLED defaults false; rollback false.
Book/ON_V2/old probe preserved; zero Breeze/order calls;
Production read-only; no push/deployment or capital change.

## November 4 - Overnight enrichment: expose-calendar-gates-for-three-new-evidence-jobs (Dev only)

Study/status: `docs/research/penny/2026-11-04-overnight-enrichment/STATUS.md`.
Current plan: `docs/research/penny/2026-11-04-overnight-enrichment/PLAN.md`.
Fixed Rs25k; immutable round/exam freezes, full failures and coverage.
Preserve V2/book/old shadows, owner changes and reserved history.
Research route is conditional, not qualified or added to any P&L book.
New overnight_execution_evidence.py archives actual entry inputs and
collects 15:49/15:51/16:03 capacity snapshots; GET comparison adds
execution_evidence. Actual fills remain UNKNOWN. Separate sibling store.
EDGE_OVERNIGHT_EXECUTION_EVIDENCE_ENABLED defaults false; rollback false.
Book/ON_V2/old probe preserved; zero Breeze/order calls;
Production read-only; no push/deployment or capital change.

## November 4 - Overnight enrichment: record-results-and-disabled-execution-evidence (Dev only)

Study/status: `docs/research/penny/2026-11-04-overnight-enrichment/STATUS.md`.
Current plan: `docs/research/penny/2026-11-04-overnight-enrichment/PLAN.md`.
Fixed Rs25k; immutable round/exam freezes, full failures and coverage.
Preserve V2/book/old shadows, owner changes and reserved history.
Research route is conditional, not qualified or added to any P&L book.
New overnight_execution_evidence.py archives actual entry inputs and
collects 15:49/15:51/16:03 capacity snapshots; GET comparison adds
execution_evidence. Actual fills remain UNKNOWN. Separate sibling store.
EDGE_OVERNIGHT_EXECUTION_EVIDENCE_ENABLED defaults false; rollback false.
Book/ON_V2/old probe preserved; zero Breeze/order calls;
Production read-only; no push/deployment or capital change.

## November 4 - Overnight enrichment: freeze-older-check-and-finalists (Dev only)

Study/status: `docs/research/penny/2026-11-04-overnight-enrichment/STATUS.md`.
Current plan: `docs/research/penny/2026-11-04-overnight-enrichment/PLAN.md`.
Fixed Rs25k; immutable round/exam freezes, full failures and coverage.
Preserve V2/book/old shadows, owner changes and reserved history.
Daily fill assumptions are not executed orders. Zero Breeze/order calls;
Production read-only; no push/deployment or capital change.

## November 4 — Overnight v2 enrichment: freeze-refined-second-round (Dev only)

Owner authorizes creative portfolio/execution improvements beyond ON_V2.
Study: `docs/research/penny/2026-11-04-overnight-enrichment/PLAN.md`.
Preserve V2, older shadows, historical exams and owner bytes. Fixed Rs25k
capital; new downside-diversification and split-entry hypotheses, paired
fill/cost stresses, fresh 2015-2018 historical check frozen before outcomes.
Public acquisition only; zero Breeze/broker calls. Production read-only
comparison exported: old shadows remain unprofitable, ON_V2 not deployed.
Current broker phase windows and unknown fills are explicit. No real order,
native capital change, push/deployment or Production edit. All verification
results, failures and remaining work are recorded in the study status.

## November 4 — Overnight v2 enrichment: freeze-portfolio-and-execution-round1 (Dev only)

Owner authorizes creative portfolio/execution improvements beyond ON_V2.
Study: `docs/research/penny/2026-11-04-overnight-enrichment/PLAN.md`.
Preserve V2, older shadows, historical exams and owner bytes. Fixed Rs25k
capital; new downside-diversification and split-entry hypotheses, paired
fill/cost stresses, fresh 2015-2018 historical check frozen before outcomes.
Public acquisition only; zero Breeze/broker calls. Production read-only
comparison exported: old shadows remain unprofitable, ON_V2 not deployed.
Current broker phase windows and unknown fills are explicit. No real order,
native capital change, push/deployment or Production edit. All verification
results, failures and remaining work are recorded in the study status.

## November 4 — Penny overnight v2: ON_V2 shadow and post-close probe (Dev only)

- [x] Plan frozen before scoring (`6532f15`); exam finalists frozen (`f11a16a`); exam opened once.
- [x] Lab parity with the shipped overnight replay: 175 closes, 0 mismatches.
- [x] Runtime `night_means` parity with the research feature: 400 cases, 0 mismatches.
- [x] Focused tests: `tests/test_overnight_v2.py`, overnight paper, oct21 shadows, scheduler goldens.
- [x] Full suite 6,147 passed, 4 skipped, 0 failed (683 s, exit 0); implementation commit `3c3b05c`
      (on top of the other agent's unpushed `e0ad826` and this study's `6532f15`, `f11a16a`).
- [ ] Push branch; owner opens the PR and deploys (paper only).
- [ ] Forward: 20+ ON_V2 closes; read `GET /experiments/edge-overnight` (`book_same_nights`,
      `postclose_probe.covers_ticket_share`, `entry_basis_counts`).
- Limits: daily-bar replays, not fills; post-close fill availability unknown; the exam FAILED its frozen rule;
  2019–2026 daily data is now seen for these rules; Production paper records not read (permission refused).

## November 4 — Penny iterative research complete (evidence-complete, Dev only)

Report: `docs/research/penny/2026-11-04-strategy-search/REPORT.md`. Three
rounds, 20 candidate configurations including a 12-genome population;
87 score artifacts, 119 focused tests passed, exact real-data baseline
parity, 20 causal prefixes and 891 sealed evidence artifacts. No robust
replacement promoted. G05 at native Rs25k: net 18,096.96 vs 14,465.31,
drawdown 2,583.14 vs 2,135.90; concentration drives much of the gain,
2025 trails incumbent and moderate execution stress removes profit.
Smart best -52.17 vs V2 -85.31, still losing; fewer trades rather than
better per-trade expectancy. Conditional bar proxies, not untouched
qualification. Active plan/evidence retain every failure and correction.
No native strategy/config/schema/capital/Production/Breeze change;
committed locally, not pushed or deployed. Any fresh execution exam is
defined in FORWARD_EXAM.md, with no job or collector enabled.

## November 4 — Penny research cnc-reference-diagnostics-frozen (Dev only, not deployed)

Study: `docs/research/penny/2026-11-04-strategy-search/PLAN.md`. Three
rounds, all failed alternatives retained; 108-stock no-split daily
cohort and partial native-minute Smart experiments. G05 daily validation
at Rs 25k: +18,096.96 vs overnight incumbent +14,465.31; drawdown
2,583.14 vs 2,135.90. Primary Rs 100k gain only 14%, severe friction
and Rs 2k fail. Conditional historical proxy; not qualification.
Smart training rescore after cash-rollover correction is complete;
its final validation/diagnostics are recorded in the study status.
27 focused checks passed; real-data shipped baseline/cache parity exact.
No runtime flag/schema/capital/deployment/Production/Breeze change.

## November 4 — Penny research final-smart-and-diagnostics-frozen (Dev only, not deployed)

Study: `docs/research/penny/2026-11-04-strategy-search/PLAN.md`. Three
rounds, all failed alternatives retained; 108-stock no-split daily
cohort and partial native-minute Smart experiments. G05 daily validation
at Rs 25k: +18,096.96 vs overnight incumbent +14,465.31; drawdown
2,583.14 vs 2,135.90. Primary Rs 100k gain only 14%, severe friction
and Rs 2k fail. Conditional historical proxy; not qualification.
Smart training rescore after cash-rollover correction is complete;
its final validation/diagnostics are recorded in the study status.
27 focused checks passed; real-data shipped baseline/cache parity exact.
No runtime flag/schema/capital/deployment/Production/Breeze change.

## November 4 — Penny research corrected-cash-and-finalists-frozen (Dev only, not deployed)

Initial source/data freeze `ca3b748`; original baseline evidence preserved.
Both three-day daily candidates lose before fees; the current multi-day
EDGE proxy loses while the existing overnight proxy is positive. Next
frozen round tests causal stock-specific overnight persistence against
that stronger incumbent, using the existing own-cash book and costs.
Plan and all failures: `docs/research/penny/2026-11-04-strategy-search/`.
23 focused mechanics/Smart/profit-lock checks pass; additional night
prefix/cash checks are recorded with the round. Validation stays sealed.
No runtime/source-binding/flag/schema/capital/Production change; no
Breeze/broker calls. Owner working bytes remain outside these commits.

## November 4 — Penny research round-3-frozen (Dev only, not deployed)

Initial source/data freeze `ca3b748`; original baseline evidence preserved.
Both three-day daily candidates lose before fees; the current multi-day
EDGE proxy loses while the existing overnight proxy is positive. Next
frozen round tests causal stock-specific overnight persistence against
that stronger incumbent, using the existing own-cash book and costs.
Plan and all failures: `docs/research/penny/2026-11-04-strategy-search/`.
23 focused mechanics/Smart/profit-lock checks pass; additional night
prefix/cash checks are recorded with the round. Validation stays sealed.
No runtime/source-binding/flag/schema/capital/Production change; no
Breeze/broker calls. Owner working bytes remain outside these commits.

## November 4 — Penny research basis-and-smart-round2-frozen (Dev only, not deployed)

Initial source/data freeze `ca3b748`; original baseline evidence preserved.
Both three-day daily candidates lose before fees; the current multi-day
EDGE proxy loses while the existing overnight proxy is positive. Next
frozen round tests causal stock-specific overnight persistence against
that stronger incumbent, using the existing own-cash book and costs.
Plan and all failures: `docs/research/penny/2026-11-04-strategy-search/`.
23 focused mechanics/Smart/profit-lock checks pass; additional night
prefix/cash checks are recorded with the round. Validation stays sealed.
No runtime/source-binding/flag/schema/capital/Production change; no
Breeze/broker calls. Owner working bytes remain outside these commits.

## November 4 — Penny research round-2-frozen (Dev only, not deployed)

Initial source/data freeze `ca3b748`; original baseline evidence preserved.
Both three-day daily candidates lose before fees; the current multi-day
EDGE proxy loses while the existing overnight proxy is positive. Next
frozen round tests causal stock-specific overnight persistence against
that stronger incumbent, using the existing own-cash book and costs.
Plan and all failures: `docs/research/penny/2026-11-04-strategy-search/`.
23 focused mechanics/Smart/profit-lock checks pass; additional night
prefix/cash checks are recorded with the round. Validation stays sealed.
No runtime/source-binding/flag/schema/capital/Production change; no
Breeze/broker calls. Owner working bytes remain outside these commits.

## November 4 — Penny strategy research (round-1-frozen, Dev only)

Owner-authorized iterative Penny/Smart/EDGE study. New research-only continuous
Smart and current classic profit-lock reference, daily thesis candidates and
bounded runner; no runtime strategy, source binding, flag, schema or deployment
change. Plan/evidence: `docs/research/penny/2026-11-04-strategy-search/PLAN.md`.
Public acquisition: 766 requests, zero Breeze/broker requests; immutable cash
snapshot, coverage and pre-score source/data freezes retained. Six initial
mechanical/causal/cash checks pass. The reserved Jan–Jul exam stays unscored.
Validation is conditional historical evidence, not untouched qualification.
Next: baseline and round-1 scores, diagnose failures, freeze later rounds.
Commit identity and post-commit consistency are recorded in the study receipts.

## November 3 — expiry-v5: E03.2 main on NIFTY and SENSEX (commit `71857c0`, DEPLOYED as Production 5e30ce0 (PR #130 merged on the owner's word), Nov 3 23:29 IST: rollback images tagged rollback-06bed07, three services built with one stamp and recreated, nginx restarted, verify_deployment.py exit 0 (receipt in sentinel-operations/release-receipts); in the engine: EXPIRY_MAIN_STRATEGY=E032, EXPIRY_E032_SHADOW_ENABLED=True, E02/E03/E03.1 off, NIFTY,SENSEX; no startup errors. No full data backup (as before: no migration). The restart may have dropped the partner's Kite login; the morning prompt asks again)

- [x] E03.2 main: notices, summary, owner rule; A/B/C shadows without Telegram trades; SENSEX lot 20 / BFO.
- [x] Tests: 5 new + E032 default; full suite 6,415 passed, 4 skipped, 1 failed (13 min 31 s): tests/test_kite_client.py::TestRateLimiter::test_management_priority_is_bounded_and_normal_work_is_fair, a timing test of an untouched module, passes alone 3 of 3 and passed in the round-8 full run; atlas regenerated.
- [ ] First live paper days: SENSEX Nov 5, NIFTY Nov 10. Check the summary's MAIN E03.2 lines.

## November 3 — E03.2 puts at 2x (commit `e102cfb`, Dev, pushed, not deployed)

- [x] Round 8 frozen (`f55034b`) and scored: PUT2 pass; alignment, delta and IV-slope fail; auction hold narrowly fails.
- [x] `expiry_e02.E032` disabled variant, own DB/cash/flag; E02/E03/E03.1 unchanged.
- [x] Parity 78 positions + 78 sizing, 0 mismatches; focused 43 passed; full suite 6,411 passed, 4 skipped, 0 failed (742 s, exit 0); atlas regenerated.
- [ ] Deployed: no. Owner: merge/rebuild, enable E032 beside E031, exam download, 20 forward tickets.

## November 3 — capital/payoff study pushed; sealed evidence complete

Source/report de0b72b pushed and remote verified. Six primary alternatives rejected; no E03.2 candidate. 49 tests, 108 primary/control plus 60 diagnostic exact histories; native/cash audit and 54 uncached prefixes pass. Thirty-four stock receipts and pinned 854-source verification pass. Report docs/EXPIRY_RESEARCH_CAPITAL_PAYOFF.md; plan docs/research/simulation/2026-11-03-expiry-capital-payoff/PLAN.md; completed STATUS.md and completion-receipt.json. No native/config/schema/flag/actual capital/Production/download or 2023/fresh-exam change. Owner bytes and old evidence preserved. This final evidence/docs commit is post-verified/pushed after creation; original sealed guard stays pinned to source de0b72b.

## November 3 — capital/payoff research complete; no E03.2 accepted

Six frozen alternatives fail improvement: cash reuse adds no normal tickets; protected credit loses, both hybrids underperform E03.1 in each year; no-brake/coarse controls do not rescue it. Report: docs/EXPIRY_RESEARCH_CAPITAL_PAYOFF.md. Plan: docs/research/simulation/2026-11-03-expiry-capital-payoff/PLAN.md; STATUS.md. 49 focused checks; 108 primary/control plus 60 diagnostic histories exact; 1,037 native long and 991 primary/control credit checks; 54 uncached prefixes. Audit draft failure retained/fixed; scores unchanged; atlas regenerated unchanged. No native/config/schema/flags/actual capital/Production/download; owner and older evidence preserved. Remaining packaging: commit source/report, sealed receipts, pinned verification and verified push.

## November 3 — prefix-audit cache defect retained and corrected

Original audit completed financial replay but failed on temporary prefix cache id reuse (exit 1). Original audit/source and error retained; v2 bypasses the old id-keyed memoizer only for temporary prefixes and compares uncached/cached full signals. Strategy scores and native source unchanged. Sixty fixed payoff diagnostic runs complete; no candidate selected. Plan: docs/research/simulation/2026-11-03-expiry-capital-payoff/PLAN.md; freeze-audit-v2.json. Next: corrected independent audit, report and sealed receipts. No native/config/schema/Production/download or owner changes.

## November 3 — payoff comparisons fail; independent audit frozen

Hybrid8 earns 7,105.60 and hybridtrend 8,394.84 ordinary versus E03.1 12,426.71; no improvement candidate. Freeze fixed reversed-direction/coarse/friction controls and independent native/cash/prefix audit. A pre-commit audit draft counted tickets across days; corrected to within-day ordinal before any diagnostic/audit score; draft retained. Twelve checks pass. Plan: docs/research/simulation/2026-11-03-expiry-capital-payoff/PLAN.md; DIAGNOSTICS.md. No native/config/schema/Production/download; old evidence and owner edits preserved. Next: audit and final report.

## November 3 — full ticket eligibility hybrid frozen before scoring

Protected credit-only loses in 2024; no promotion. Freeze the hybrid retaining the original affordable ticket check and multi-lot E03.1 runners, plus unbraked controls to distinguish payoff from inherited cash brakes. Twelve mechanical checks pass. Plan: docs/research/simulation/2026-11-03-expiry-capital-payoff/PLAN.md; HYBRID.md and STATUS.md. Next: score, causal/accounting audits and final report. No native/config/schema/Production/download or actual risk change; owner and previous evidence preserved.

## November 3 — capital ledgers fail to add ordinary fills; directional credit frozen

Ledger freeze f34ceb9 reproduces 99 baseline histories; both cash-reuse arms equal ordinary/adverse E03.1 at 41 tickets, NET worsens severe. Next frozen round changes payoff on the same trend cue: protected opposite-side 50-point credit vertical, eight-minute or thesis/15:14 hold. Includes both leg fees/capacity, own-cash model, explicit margin/atomic execution limits and conservative paid-long residual accounting. Nine checks pass. Plan: docs/research/simulation/2026-11-03-expiry-capital-payoff/PLAN.md; CREDIT.md. No engine/config/schema/Production/download; old evidence/2023/future exam preserved. Next: credit score and audits.

## November 3 — capital reuse / directional payoff study (Dev research)

Owner broadens research risk authority; no live risk or deployment follows. Test returned-cash turnover versus a funded daily loss ledger, and profit-only repeated original E03.1 entries. Separate protected directional-credit payoff round follows. Plan: `docs/research/simulation/2026-11-03-expiry-capital-payoff/PLAN.md`. Baseline first; 2024/2025 remain seen, 2023/future exam protected. No native/config/schema/Production/provider/download change. Earlier work/owner bytes preserved.

## November 3 — two-sided book and risk dial (commit `b34e259`, Dev, pushed, research only)

- [x] Two-sided quiet-day seller frozen (`140baeb`) and failed (2 / 0 of 20 arms).
- [x] Risk dial frozen (`06fb77f`): 1x recommended; 2x the next efficient step after fresh evidence.
- [x] No runtime, config, schema or Production change; atlas unchanged; no download; 2023 not opened.
- [ ] Owner: exam download, forward paper, then the fresh-data sizing rerun.

## November 3 — anticipation research/evidence remote-verified; trigger disclosure clarified

Source 22f8845 and evidence 23e94d9 pushed/remote verified. Report clarifies that target labels count filled exits after a 2x/5x bid trigger, while final prices may differ; all cash/return models use actual later fills and fees. No strategy, label, score, freeze or original sealed receipt changed. Plan: docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md; completed STATUS.md. 53 tests, 111 histories, 1,580 repeated native positions, 37,574 labels and 210 prefixes verified; 38 receipts/854 pinned sources. No native config/schema/flag/actual risk/Production or download change; final docs push follows.

## November 3 — expiry anticipation research pushed; no risk or strategy promotion

Research **22f8845** pushed and remote-verified. Five frozen rounds/nine hypotheses: extra second-lot reserve adds 9% model profit at worse downside; fixed precursor/return/forest models and forecast-gated sizing fail acceptance. 53 focused checks, 111 histories / 1,580 repeated native positions / 1,654 sale slices, 37,574 labels and 210 prefixes exact. 38 stock receipts, pinned 854-source-file verification; evaluator PnL null. Report docs/EXPIRY_RESEARCH_ANTICIPATION.md; plan docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md; completed STATUS.md and completion-receipt.json. No qualification, native config/schema/flags, actual risk, API download or Production change. E03.1 remains off; 2023/future exam and owner work preserved. This evidence/docs commit is verified and pushed after creation.

## November 3 — expiry anticipation study complete: no accepted candidate (Dev research)

Five frozen rounds/nine primary hypotheses reject extra-risk and predictor-based replacements. A 25% reserve allowance adds about 9% ordinary profit, but severe loss rises from 3,234 to 4,131; forecasts and nonlinear combinations do not supply consistent after-cost heroes. Report docs/EXPIRY_RESEARCH_ANTICIPATION.md; plan docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md; STATUS.md. All 111 saved histories / 1,580 repeated native positions / 1,654 sale slices match; 37,574 labels and 210 prefix rebuilds exact; 53 focused checks pass; atlas identical. No engine/config/schema/flag/Production/download or actual risk change; 2023/future exam preserved. Remaining packaging: source commit, sealed/pinned receipts and verified push.

## November 3 — forecast-gated risk allocation fails; nonlinear factor check frozen

SMART_RUNNER25 adds only 90.84 ordinary / 42.09 adverse over two seen years, worsens drawdown and underperforms 2024. No native candidate. One final fixed nonlinear check tests interactions missed by linear models: shallow 64-tree day-bootstrap forests, 6-day leaf support, training-only splits, fixed shrinkage and 2x/5x monetary targets; no grid or best-seed selection. Sixteen focused checks pass. Plan: docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md; FOREST.md. No engine/config/schema/Production/download; 2023/future exam unchanged. Next: forest score, final audits/report/push.

## November 3 — standalone return models fail risk/causal tests; selective allocation frozen

HERO_RETURN trained on 2024 earns 3,642 / 3,483 in 2025 but drawdown exceeds 3,500; backwards-year and causal tests lose. DOUBLE_RETURN loses. Keep all failures. New SMART_RUNNER25 consults only the existing past-quarter forecast to allocate a second lot on unchanged E03.1 entries; no retraining/threshold change. Clock-matched extra-lot control included, same 25% reserve ceiling and original risk-scaled acceptance. Fifteen research checks pass. Plan: docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md; SMART.md. No engine/config/schema/Production/download; protected exam unchanged. Next: final score and audits.

## November 3 — executable-tail forecasts find no economic admissions; monetary objective frozen

First model round labels 18,787 overlapping causal cases across 105 already-seen expiries, training one year before scoring the other and quarterly using only prior quarters. Full-premium probability hurdle admits no trades; that is no profit, not a successful safe trader. New frozen objective forecasts actual adverse net returns (same features/calendars/limits) so genuine stop economics are tested without tuning a probability threshold. Twelve research checks pass. Plan: docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md; RETURNS.md. No engine/config/schema/Production/download; original labels/results/exams preserved. Next: score and independent audit.

## November 3 — modest-risk gains fail risk-scaled test; anticipation model frozen

Sizing freeze 83fdf76 reproduces E03.1; 25% extra reserve adds only about 9% ordinary profit and worsens severe loss. RUNNER25/SCALE25 not accepted. Before any target labels or fit, freeze two causal forecasts (executable 2x/5x before stop/time) using fixed price/volume/OI/futures features, day-weighted regularized models, cross-year and past-only quarterly books. Ten focused checks pass. Plan: docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md; PRECURSORS.md and STATUS.md. No engine/config/schema/Production/download; 2023/future exam protected. Next: score, audit and report.

## November 3 — expiry anticipation / modest-risk study (Dev research)

Owner authorizes a little more research risk, not extreme risk or deployment. Fixed 25% extra reserve tests a second-lot runner against an equal-budget sizing control; a separate frozen study will test pre-move price/volume/OI/futures features. Plan: `docs/research/simulation/2026-11-03-expiry-anticipation/PLAN.md`. 2024/2025 seen, 2023/future exam protected. Baseline first, preserve failures. No engine/flag/schema/Production/download or live capital change.

## November 3 — closing-auction and seller study (commit `dd1daa9`, Dev, pushed, research only)

- [x] Auction drift frozen (`b7c90bd`, v2 `bd2a31d`), scored: H1 86% as frozen / 60% corrected, H2 fail, trade fail.
- [x] Breeze history shows an indicative auction index from 15:20 (8 days); Kite's stays frozen. Recorded.
- [x] B / BH re-valued with settled legs: -3,007 / -6,313. Seller iron butterfly (`176e7b5`): rejected.
- [x] No runtime, config, schema or Production change; atlas unchanged; no download; 2023 not opened.
- [ ] Owner: E03-family exam download, forward paper for E03/E03.1.

## November 3 — E03.2 evidence packaged and reverified (Dev only)

Research 9950a6c pushed; evidence/docs a397ce3 verified. Stock receipt replay matches 854 pinned source files and original money. Post-packaging explicit-file verification again passes 55 checks; README avoids recursive collection of frozen source copies/pinned checkout. No source strategy, result, freeze or original helper guard changed. Plan: docs/research/simulation/2026-11-03-expiry-e032-structure/PLAN.md; completed STATUS.md. E03.1 unchanged/off; no winning E03.2, deployment or download. Final docs push follows immediately.

## November 3 — E03.2 second investigation pushed; no winning replacement

Research **9950a6c**, pushed and remote-verified; evidence/docs receipt follows in this commit. Six new primary mechanisms rejected. Fast quote-pressure prediction loses after spread/fees (30s midpoint +3.09 vs net -49.28, 298 overlapping events/four seen days; not portfolio profit). 55 focused checks, 63 exact book histories / 1,287 repeated records; unchanged atlas/runtime. Stock helper checks 24 receipts with invalid butterfly orphan claims and null evaluator PnL; pinned verification matches 854 source files. Report docs/EXPIRY_RESEARCH_E032_STRUCTURE.md; frozen plan docs/research/simulation/2026-11-03-expiry-e032-structure/PLAN.md; STATUS.md and completion-receipt.json record final work. No qualification, enable, download, migration or deployment. E03.1, original owner bytes, 2023, future exam and Production 06bed07 unchanged. Future independent execution/data work is separate.

## November 3 — E03.2 second investigation complete: no replacement (Dev research)

Six distinct frozen mechanisms failed E03.1 comparison: patient entry, option-price leadership, failed auction, valuation, vertical and butterfly payoffs. Recorded quote pressure also fails after actual costs: mean 30-second midpoint +3.09, spread/depth 3.73, fees 48.64, net markout -49.28 across 298 overlapping events/four seen days; EVALUATOR, not portfolio profit. Report docs/EXPIRY_RESEARCH_E032_STRUCTURE.md; frozen plan docs/research/simulation/2026-11-03-expiry-e032-structure/PLAN.md, active completion STATUS.md. All 63 full histories/1,287 repeated records reconcile; 55 focused checks pass; atlas regenerated identical. Butterfly orphan continuation rejected, all failures retained. No engine/config/schema/Production/flags/download; 2023 and future exam protected, E03.1 unchanged. Remaining packaging: commit identity, sealed/pinned receipts and verified push.

## November 3 — E03.2 payoff combinations rejected; quote-level test frozen

Verticals earn less and lose in 2025; butterflies lose with an unresolved pack. Six primary mechanisms now rejected. A fixed 30/120-second displayed-imbalance evaluator is frozen on the five already-seen 2026 NIFTY recordings before return scoring; actual next-quote ask/bid depth and native fees, unavailable exits retained. EVALUATOR only, not portfolio profit. Eighteen research checks pass. Plan: docs/research/simulation/2026-11-03-expiry-e032-structure/PLAN.md; MICRO.md. No engine/config/schema/Production change or download; atlas unchanged. Remaining: evaluator, forensic reconciliation and final report.

## November 3 — E03.2 structural entries rejected; payoff tests frozen (Dev research)

Reclaim loses; VALUE_CHECK earns 6,293 ordinary / 5,643 adverse versus E03.1 12,427 / 11,498. Round 3 tests equal-budget debit verticals and butterflies with all leg costs, explicit simultaneous-pack assumption and own-cash gross-long checks. Fourteen focused research tests pass. Plan: docs/research/simulation/2026-11-03-expiry-e032-structure/PLAN.md; payoff contract ROUND3.md. No engine/config/schema or Production change; atlas unchanged; 2023 protected. Remaining: payoff scores, microstructure data audit, report.

## November 3 — E03.2 round one rejected; new structural tests frozen (Dev research)

PATIENT earns less at normal/adverse fills, despite improving the severe model; OPTION_LED loses and halts. E03.1 baseline reproduces all daily events. Round two freezes failed-auction reclaim and fee-aware valuation hypotheses in ROUND2.md before scoring. Plan: docs/research/simulation/2026-11-03-expiry-e032-structure/PLAN.md. Ten focused research tests pass. No engine/config/schema/Production change; atlas unchanged; 2023/future exam protected. Remaining: structural score, audits and report.

## November 3 — E03.2 information/execution investigation (Dev only)

Owner reopens research beyond the failed first E03.2 search. Plan: `docs/research/simulation/2026-11-03-expiry-e032-structure/PLAN.md`. Distinct option-price leadership and patient-entry mechanisms, frozen before scoring; 2024/2025 remain seen, 2023 and the future exam protected. No engine, flag, Production, download or capital change. Baseline/parity first; accept failures.

## November 3 — E03.2 search (commit `c5d8a74`, Dev, pushed, research only)

- [x] Morning 09:30-13:00 frozen test (`68db264`): FAIL in both years, worse than random entries.
- [x] Late 15:00-15:15 frozen test (`2494709`): FAIL (3 tickets in 2024, none in 2025).
- [x] In-sample: roll 144, earned ticket 6, near-the-money 24, lot preference 8, genome 677: all
  rejected; ledgers `trials.csv`, `genome-trials.csv`, `diagnostics.json`.
- [x] Learning: 7-8% buy limit cuts the severe-fill loss by about a quarter, normal fills unchanged.
- [x] No runtime, config, schema or Production change; atlas unchanged; 2023 not opened; no download.
- [x] E03-family exam rules frozen before the data exists: `EXAM_E03_FAMILY.md` (approved E01.1 download shape).
- [ ] Owner: the exam download (through the download skill), forward paper for E03/E03.1.

## November 3 — E03.1 source pushed; disabled / not deployed

Implementation **65cccb7**, pushed and remote-verified on the same Dev branch; finalists frozen at 0c7f414. Report: `docs/EXPIRY_RESEARCH_E031.md`; plan/contracts: `docs/research/simulation/2026-11-03-expiry-e031/PLAN.md`. Small defensive fitted improvement, severe losses retained; no qualification. 6,118 engine tests passed / 4 skipped, 43 focused checks passed. Stock evidence helper verifies four partial shadow modules; pinned checkout verifies 854 source files and identical receipts/money. Later doc commits change HEAD, so use study `verify_evidence.py`; original guard/request/report are preserved. All 17 forward source/config hashes, owner original bytes and Production 06bed07 verified unchanged. No .env edit, existing-store migration, activation, orders or deployment. Remaining: new paired forward paper and execution evidence, then separate GitHub promotion review. No C/N11/primary-rule changes; 2023 protected.

## November 3 — E03.1 defensive paper candidate complete (Dev; off, not deployed)

Report: `docs/EXPIRY_RESEARCH_E031.md`; contracts/remaining:
`docs/research/simulation/2026-11-03-expiry-e031/PLAN.md` and `IMPLEMENTATION_PLAN.md`.
- New `expiry-e031-v1` / E031 variant: E03 entry/runner/reserves unchanged,
  initial stop 35%, pre-runner trigger floor 1.1x after a 50% peak gain. Own
  `.expiry-e031.db`, `EXPIRY_E031_SHADOW_ENABLED=false`; policy saved per ticket.
- SMALL fitted gain: continuous ordinary +12,426.71 vs E03 +11,956.35; adverse
  +11,497.60 vs +11,114.83. Six ordinary incremental days, ex-largest +288.71.
  Worst ordinary day -478.01 vs -568.26. SEVERE LOSES 3,234.08; not qualified.
  2024/2025 seen, 2023 protected. 55 sweeps + 149 new genome combinations;
  FOLLOW and adaptive selectors rejected; no further tuning after 0c7f414 freeze.
- Verification: 99 original E03 histories exact; 391 native position replays /
  407 sale slices zero mismatches; 43 focused checks; full engine 6,118 passed,
  4 skipped, 53 warnings, 694.61 seconds, exit 0. Existing warnings and Penny
  fixture shutdown logging error retained. Atlas regenerated (295 modules).
  Commands/results: study `verification.json`. Tests establish mechanics only.
- Dev only, implementation commit/push receipt follows. No .env edit or existing
  store migration; separate E031 DB only on future enable/tests. No broker,
  message, primary ledger, Production, N11/N11T, A/B/C or E02/E03 rule changes.
  Existing owner work preserved; Production 06bed07 unchanged. Stop floors can gap.
- Remaining: separately authorized GitHub rollout and new paired forward paper
  tickets/execution evidence, at least 20 closed before review, both book and
  matched-ticket comparisons. No automatic promotion or C replacement.

## November 3 — E03.1 finalists frozen before execution stress (Dev only)

99 E03 position/event histories reproduce exactly across both seen years and all three fill scenarios. Six causal mechanism tests pass. Mechanism sweep and 149 new genome combinations retained; two finalists frozen in `finalists-freeze.json`. The defensive rule tightens stop to 35% and adds a 1.1x trigger floor after a 50% gain; the trend extension finalist has larger but less uniform fitted gains. No qualification, new download, native code/config/schema change or deployment. Next: frozen robustness, selection-decay and uncertainty checks; accept failures. Commands: study.py baseline/sweep/genome, pytest test_lab.py (6 passed), atlas (295 modules). Plan: docs/research/simulation/2026-11-03-expiry-e031/PLAN.md.

## November 3 — E03.1 investigation (Dev research, active)

Owner authorizes bounded iterations beyond E03. Plan/contracts/acceptance: `docs/research/simulation/2026-11-03-expiry-e031/PLAN.md`. 2024/2025 are seen development; 2023 remains protected. Baseline parity first, loss diagnosis, entry/exit mechanism sweeps, bounded combinations and finalist stress. No extra risk, activation, Production/N11/A/B/C changes or downloads. A failed investigation finishes as learning rather than a forced promotion.

## November 3 — E03 (commit `d85a690`, Dev, pushed, not deployed)

- [x] Hero search on seen NIFTY 2024/2025: census, ticket surface, E02.1 runs, kicker,
  open-interest wall break, bigger ticket, volatility filters; every entry-side hero
  idea rejected and recorded (`trials-explore.csv`, 34 book runs).
- [x] E03 = E02 R3 entry + up to 3 lots in Rs 1,250 + 200-point cap + half sold at 2x,
  runner floor at cost, 50% keep, 10x: +11,956 / +11,115 in-sample (E02 +6,901 /
  +6,260 on the same cap), worst day unchanged, severe fills -3,273.
- [x] E01.1 on NIFTY 2024: -9,012 over 46 tickets (rules frozen before 2024 opened).
- [x] Paper variant in `expiry_e02.py`, flag `EXPIRY_E03_SHADOW_ENABLED=false`, own DB
  and cash; 29 E02/E03 tests pass; lab-paper parity 82 positions, 0 mismatches; full
  suite 6,110 passed, 4 skipped, 0 failed (661.8 s; run before a one-line status-version fix, after which the 29 E02/E03 tests pass).
- [ ] Deployed: no. Owner decides merge/rebuild and enabling E03 with E02.
- [ ] Forward: 20 closed E03 tickets paired with E02 before any promotion.

## November 3 — E02 completion receipt (source 3deaad0 pushed; not deployed)

Report: `docs/EXPIRY_RESEARCH_E02.md`; detailed commands/results and limitations:
`docs/research/simulation/2026-11-03-expiry-e02/verification.json`.
- Native Dev paper incubator: `3deaad0`, pushed and remote-verified. Flag remains
  false, no main-rule promotion, real orders, messages, cash reset or deployment.
- Original `f2b95cd` clean 2024 exam FAILED. Later R3 is a joint fit on seen
  2024/2025: +Rs 6,328.74 ordinary / +Rs 5,669.02 adverse, 42 tickets, worst
  adverse day -Rs 591.11. Severe high/low execution LOSES Rs 3,219.14. Future
  profitability and SENSEX remain unqualified; all failed/search results retained.
- Verification: engine test directory 6,102 passed, 4 skipped (701.35 s); current
  focused 39 passed, covering three assertions added after full collection.
  172 expiry/scheduler checks passed; 39,375 pure bar signals and 102 native
  position records match. Warnings/shutdown noise are recorded, not suppressed.
- Pinned unmodified evidence helper verifies 852 source files, identical money
  and receipts. It binds Git HEAD too; use round03/verify_evidence.py after doc
  commits. No guard/request/original report is relaxed. Atlas:295 modules.
- Existing owner work preserved; N11/N11T, primary A/B/C and their money/policies
  unchanged except one held-research-token addition to the existing batch.
  Production `06bed07` untouched. No .env edit; new separate E02 DB is created
  only by future enable/tests, no migration of existing state.
- Remaining: independently observed forward paper evidence, data-basis/fill
  assessment, then a separate promotion decision; SENSEX full-chain research.
  Keep 2023 protected. No new download calls/quotas authorized or used here.

## November 3 — E02 R3 paper incubator built (Dev, disabled, not deployed)

Report: `docs/EXPIRY_RESEARCH_E02.md`; contracts/acceptance:
`docs/research/simulation/2026-11-03-expiry-e02/round03/IMPLEMENTATION_PLAN.md`.
The original f2b95cd untouched exam FAILED. Authorized later joint fitting
(R3, both years seen) found a one-lot strong-trend pullback: +Rs 6,328.74 ordinary,
+Rs 5,669.02 adverse across 2024/2025, worst day -Rs 591 adverse, realized drawdown
about Rs 1,500, sampled marked drawdown about Rs 1,750. Severe high/low execution
LOSES Rs 3,219; no qualification or guaranteed-profit claim. 2,746 genome
candidate evaluations plus retained neighbour/stress checks; 22/27 final coarse
neighbours remain positive. Source/candidate hashes in round03/forward-freeze.json.
New expiry_e02.py reads existing tick evidence, no provider/order/message client;
separate cash/state DB. EXPIRY_E02_SHADOW_ENABLED defaults false; off still
manages open legs. At most one held token joins the existing quote batch (no
extra request). NIFTY lot65 only; SENSEX unqualified. Native money/policies of
A/B/C unchanged (AST proof); no N11 or Production changes. 39 focused checks
pass, 172 expiry/scheduler tests pass, pure signals match 39,375 bars. Full
engine suite is RUNNING; its result is not assumed here. Atlas:295 modules.
Next: finish verification/report receipts, push Dev; collect new forward paper
evidence only through a separate GitHub promotion/enable decision.

## November 3 — E02 reserved exam failed; authorized iterations continue

Freeze `f2b95cd` was scored once on 2024 and both candidates failed. CORE
-Rs 3,083.58 ordinary / -Rs 3,191.26 adverse; RUNNER -Rs 3,079.55 / -Rs 3,096.31.
No passing verdict or runtime promotion. The original exam is immutable.
Continuation: `docs/research/simulation/2026-11-03-expiry-e02/round03/PLAN.md`.
2024 is now seen development alongside 2025; 2023 remains protected. One-lot
sizing reduces 2025 losses/drawdown but does not repair 2024's negative entries.
Unbraked 2024 controls lose more, so raising the risk allowance is rejected.
A new joint seen-year genome round retains original cash/day limits, a one-lot
cap and all trial/failure records. Any positive result will still require new
forward evidence. No Production/N11/config/schema/deployment changes.

## November 3 — E02 final candidate freeze (Dev research; 2024 exam next)

Plan: `docs/research/simulation/2026-11-03-expiry-e02/PLAN.md`; implementation
receipt `76c6b0b`. Source/data/fees and the two finalists are bound in
`freeze-final.json` before any 2024 strategy score. 2023 stays protected.
Round 01/02 and two chronological fits recorded 1,122 rule evaluations (including
cross-round duplicates). CORE and RUNNER use the same causal 10-minute breakout
entry, 20% premium stop and 15-minute hold; take 2x versus seek 3x with a floor.
2025 development CORE +Rs 18,882 ordinary / +Rs 17,003 adverse, RUNNER +Rs 22,178 /
+Rs 20,265. Both have 22/23 positive coarse neighbours. Native-money/controller
and fixed-entry friction checks pass; 18 research tests pass. Broader 2025
chronological genome fits LOST on later quarters: retained as selection-decay
warnings, not hidden by the fitted finalists. No automatic adaptive trader.
Next: committed freeze, one 2024 exam, accept its verdict, then only a supported
Dev paper candidate. No strategy/config/schema/N11/Production/deployment change.

## November 3 — E02 iterative development authorized (Dev research, active)

Owner authorized multiple improvement/search iterations after E01.1's negative
larger-history exam. Plan/contracts/acceptance: `docs/research/simulation/2026-11-03-expiry-e02/PLAN.md`.
2025 and already-seen 2026 are development. The 52-session 2024 expiry-option
archive is reserved for one final committed exam; its broader market regime
was seen by F&O research. 2023 stays protected. No new history calls.
Baseline: 106 archived E01.1 position/event records reproduce exactly. New
long-option replay: Rs 25,000 own cash, Rs 2,500/day original premium/fee reserve,
maximum two tickets, pre-submission limits and drawdown brakes. Round 01 logged
290 unique seeded genomes on 2025; development leaders are positive, with no
out-of-sample claim. Next: failure diagnosis, more rounds, neighbours and
selection-decay checks, at most two frozen finalists, then one 2024 exam.
Tests cover causal clocks, native fees, reserves, orders and missing evidence.
No runtime/config/schema/capital/N11/Production or deployment change.

## November 3 — E01.1 research commit and archive verification receipt

Scores/report pushed as `22a19f4`; pre-score freeze `99d3de3`, documentation
receipt `4caa79c`. Report and continuation: `docs/research/simulation/2026-11-03-expiry-year/README.md`.
Both proposed new exits failed; the paper rule stays unchanged. The final audit
checks 139 passing expiry/research tests and 4,032 comparison records. The stock
helper's moving-checkout check flags the new report commit itself (HEAD changed,
all 850 policy source hashes unchanged). `verify_archive.py` verifies the same
receipt/money with the unmodified helper at pinned `4caa79c`; proof in
`pinned-audit.json`. Original report/failure retained, no guard relaxed. This
receipt changes no strategy, configuration, schema, N11, Production or capital;
no deployment. Owner working changes remain unstaged and preserved.

## November 3 — E01.1 new-history completion

- [x] Freeze `99d3de3` before validation/2025 results; report: `docs/research/simulation/2026-11-03-expiry-year/README.md`.
- [x] 96 eligible new ten-second dates, 220 conditional pockets; 53-session NIFTY 2025 minute C proxy separate.
- [x] Unavailable dates retained; seen-window ledger updated; 2023 untouched.
- [x] 139 tests pass; 42 archived legs exact; 4,032 comparison records and 7,967 execution events audited; skill evidence checks pass.
- [x] Both novel exit changes rejected under frozen rules; primary C remains E01.1 with a 25% stop.
- [x] Owner working changes preserved; Production `06bed07`, runtime/config/schema/capital/N11 unchanged; no deployment.
- [ ] Future evidence: full afternoon chain and forward paired comparison; no automatic promotion or download authorization.

## November 3 — E01.1 freeze commit receipt (`99d3de3`, Dev only)

Frozen plan: `docs/research/simulation/2026-11-03-expiry-year/PLAN.md`.
Source, inputs and two candidates are committed before validation. 12 tests
passed; 42 archived legs match. Atlas regenerated with no diff. No runtime,
configuration, schema, Production or deployment change. Existing owner working
changes remain unstaged. Next: score the frozen validation and 2025 windows once.

## November 3 — E01.1 new-history study (freeze checkpoint, Dev only)

- [x] Read inherited E01.1 and frozen EXAM_YEAR; verify expiry-v4 source and Production checkout 06bed07.
- [x] Preserve existing owner changes; snapshot only selected read-only evidence, no API calls or pre-2025 prices.
- [x] Coverage: 100/110 complete paired afternoon grids; minute C proxy separately scoped.
- [x] Archived parity 42 legs, zero mismatches; 12 research tests pass.
- [x] Exactly two candidate mechanisms registered; no holdout outcomes inspected before freeze.
- [ ] Commit freeze, score once, audit and record final status/results.
- [ ] Runtime improvement: only if supported; no promotion or deployment authorized here.

## November 3 — N05 partner correctness (commit `60336db`, Dev, pushed, not deployed)

- [x] N05-T1 card tick on the bar-close grid (:08 and :38 after each 5-minute close).
- [x] N05-S1 SENSEX participation from NIFTY futures in the partner scan; index-bar source tested, not adopted.
- [x] N05-K3 chased entry measured by its own cost.
- [x] N05-P2/P3 update enqueue clock; future clocks in looks; plan fut_source.
- [x] N05-W1 "exit on a 5-min close" wording.
- [x] N05-R1 wrap ends a card at its premium SL when that came first.
- [x] N05-B1 past-day sync rows never shrink.
- [x] N05-C2 PLAN before CLOSE for a late buy.
- [x] N05-A1 positions read recorded; the review says when not read after the close.
- [x] N05-PP `partner_protect_score` frozen (v1-13b21f18f0f1), from Nov 4.
- [x] Flaky F&O scheduler test made deterministic.
- [x] Tests: full suite 6,368 passed, 4 skipped, 0 failed (757 s); N03-N05 file 20 passed
- [ ] Deployed (owner: not now) and verified.

## November 3 — N04 partner fixes (commit `d395433`, Dev, pushed, PR open, not deployed)

- [x] N04-A a carded buy in the window takes the card's stop/target; other buys told they are not the card's.
- [x] N04-B DAY giveback from the day's best, once a 10% step, while up.
- [x] N04-C the partner's login stored and restored at startup; "restarted and is on again".
- [x] N04-D OI walls around the chain's parity forward (partner paths).
- [x] N04-G every buy order costed in the loss at the stop.
- [x] N04-H card strike at the parity forward's ATM.
- [x] Research: arm B scored (8 of 166, +₹5,463, mixed): not enabled.
- [x] Tests: full suite 6,360 passed, 4 skipped, 0 failed (763 s); N03/N04 file 17 passed
- [ ] Deployed and verified on the next session.

## November 3 — N03 partner fixes (commit `b9b0d2c`, deployed as Production 06bed07, PR #129)

- [x] N03-P1 plan priced on the option's own forward (parity, else carry); levels unchanged.
- [x] N03-L1 every stop moved down told (AGAIN); key carries the old level.
- [x] N03-L2 a stop still in profit "gives back profit".
- [x] N03-R1 refusal: Zerodha's whole margin check, open trades named; share only from a limit price.
- [x] N03-E1 card EXIT/target/square-off name their card and buy window.
- [x] N03-K1/K2 coach: no "gave no stop"; "Exited with the card" only at/after a message exit.
- [x] N03-C1 close countdown from the send time.
- [x] Tests: full suite 6,350 passed, 4 skipped, 0 failed (745 s); partner files 333 passed
- [x] Deployed Nov 3 08:47 IST: PR #129 merged (06bed07), Production fast-forwarded, release stamped (SENTINEL_RELEASE_SHA 06bed07, build 2026-11-03T03:15:20Z), python-engine, node-gateway and agent built one at a time and recreated, nginx restarted; all healthy; `scripts/verify_deployment.py --expected-sha 06bed07…` exit 0 (receipt in sentinel-operations/release-receipts). `.env` untouched, no data backup (as before). The restart dropped the partner's 08:08 login; the 09:00 prompt asks again.
- [ ] Verify the acceptance lines on today's session (plan_forward basis, LOWERED per move, REFUSED wording, card tag, coach, CLOSE).

## November 3 — Rollout receipt (Production c227c23, PR #128)

- The owner's go-ahead ("ship that too"). PR #128 merged 18:31 UTC Nov 2 (00:01 IST) as c227c23: the EDGE exit fix and docs only.
- **Deploy:** Production fast-forwarded, release stamped, python-engine, node-gateway and agent built one at a time and recreated, nginx restarted. `.env` untouched. No full data backup, as before.
- **Verification:** `scripts/verify_deployment.py` passed, receipt in `sentinel-operations/release-receipts/`. Local and public `/api/health` 200. No error lines in the engine log since start. EDGE, scheduler closure and fresh-start tests 132 passed, 1 skipped; whole suite not rerun for this one function.
- **Engine, read-only, 00:04 IST:** the fix is in the image. Paper equity Rs 2,50,000, stance 1.0 base, tolerance on, real-money switch off, expiry-v4. EDGE paper's AVONMORE and OPTIFIN still open.
- The restart's catch-up skipped (`before_1515_IST`), so this exit path first runs for real at the 15:15 job today.
- [ ] Nov 3 after 15:15, read-only: `penny_edge_force_exit` for AVONMORE, no `penny_edge_exit_failed`, and a sensible exit price and reason in `positions`.

## November 2 night — Rollout receipt (Production 39b8d81, PR #127)

- PR #127 merged 18:21 UTC (23:51 IST) as 39b8d81 on the owner's explicit order: 16 commits, N11T, E01, E01.1 as expiry-v4, the paper fresh start.
- **Deploy:** Production fast-forwarded. `SENTINEL_RELEASE_SHA` and `SENTINEL_BUILD_UTC` set, python-engine, node-gateway and agent built one at a time and recreated, nginx restarted. `.env` untouched.
- **Verification:** `scripts/verify_deployment.py` passed, receipt in `sentinel-operations/release-receipts/`. Local and public `/api/health` 200. All services healthy.
- **Engine, read-only, 23:55 IST:** `FNO_BOOK=N11`, book start 2026-11-03, paper equity Rs 2,50,000, stance 1.0 base, no strikes, shared risk view available. Tolerance on, Rs 6,250, k 1.75. Real-money switch off. expiry-v4, shadow-v8, `expiry-e011-v2`, C's stop 25%, `CL` equals the old C. The 90 old ledger rows (-33,843.73) are all kept. `fno_n11_second_lot` is created at the first F&O tick.
- **Not done:** the runbook's full stop-everything data backup. This release changes no stored data, and earlier deploys ran the same way.
- **One error in the log:** `penny_edge_exit_failed err='date'` from the startup catch-up. An older bug, in code this release didn't touch: see the plan. Fixed and deployed in c227c23, the section above.
- [ ] Nov 3, read-only: first F&O tick sends the risk alert (full size, equity Rs 2,50,000) and creates `fno_n11_second_lot`. From 12:59, expiry rows say expiry-v4 and shadow-v8. `CL` and `CE011R` copy each C ticket.

## November 2 night — One release: N11T, expiry-v4, paper fresh start

- Read `docs/EXPIRY_RESEARCH_E011.md` and `docs/FNO_RESEARCH_N11T.md`, then `python-engine/fno_book_start.py`.
- Owner's explicit order to merge and deploy as one. The real-money switch wasn't touched. No `.env` change.
- Verification: whole engine suite 6,052 passed, 4 skipped, in two halves one after the other (3,171 and 2,881, `pytest_exit=0` each). `test_fno_book_start.py` 15 passed. `test_expiry_e011.py` rewritten for v4. Native replay `verify_main.py`: 16 cases, 290 legs, zero mismatches against the pre-swap engine. Atlas regenerated, 293 modules.
- `verify_native.py` and the study's `arms.py` describe the engine before the swap: use commit 3c23adf for the former and f457d9b for the score.
- Tests prove the code matches the rule. They don't show the rule makes money.
- [ ] Nov 3, read-only: `expiry_paper_days.state` says expiry-v4 and shadow-v8; `CL` and `CE011R` copy each C ticket; the F&O risk alert says full size with equity Rs 2,50,000.

## November 2 — E01.1 in Dev

- Read `docs/EXPIRY_RESEARCH_E011.md`, then the study's `README.md`, `PLAN.md`, `OUTCOME.md` and `EXAM_YEAR.md`.
- Commits: freeze f457d9b, score 7818c62, engine in the commit carrying this section (`git log -1 -- python-engine/tests/test_expiry_e011.py`). Pushed on `codex/production-correction-hedge-p0`. Not merged, not deployed. Production d52642f, checked read-only.
- Verification: whole engine suite 6,034 passed, 4 skipped, in two halves run one after the other (3,265 and 2,769, `pytest_exit=0` each). Affected expiry, isolation and cost tests 136 passed. Study tests 11 passed. Lab parity 72 legs, zero mismatches. Native parity 16 cases, 28 shadow legs, zero mismatches, `native-parity-NATIVE_E011.json`. Atlas regenerated, 292 modules.
- `freeze.py verify` deliberately no longer matches the working tree, because the engine changed after the score. To reproduce the score, check out f457d9b.
- Config: `EXPIRY_E011_SHADOW_ENABLED`, default true. No `.env` change or migration. A deploy would also carry N11T and CE01.
- Tests prove the code matches the rule. They don't show the rule makes money. September is seven call tickets on two days, one of them most of the gain, and the eight October sessions were seen.
- A bug of mine worth remembering: `_new_position` reads a position's first stop from `POLICIES` by play name, so a research candidate under an unknown name silently has no stop. The first genome ran that way. `_local/ga-no-stop-bug/` keeps it; `parity.py` and `test_e011.py` now pin it.

## November 2 — F&O and expiry inheritance ready

- Read [F&O inheritance](FNO_SUCCESSOR_HANDOVER_2026-11-02.md) and [expiry inheritance](EXPIRY_SUCCESSOR_HANDOVER_2026-11-02.md) separately; source snapshot7711521. Find this documentation commit with git log against either handover path.
- Verification: local links and git diff --check pass; original owner dirty slices unchanged; E01 final packet reports EVIDENCE_CHECKS_PASSED/zero errors/898 files; four September CSVs each4500 rows and3347 missing source seconds in total, not gap-free ticks.
- State: E01/N11T pushed in Dev, not in Production d52642f; E01.1 unimplemented/unscored; E02 export-only work uncommitted and deferred. No source/config/schema changes, atlas regeneration, application-suite run or new profit claim in this slice.
- Production checked read-only: engine running, same start2026-11-02T03:29:35.254673416Z. No edit/restart/deploy/order/download. Next work follows the owner-selected handover queue; preserve all existing dirt and frozen evidence.

## November 2 — E01 evidence-packaging path correction

Native feature9dd4881 and identity7747344 are pushed, Dev only. The first final packet failed before copying study files because of relative-versus-absolute path handling; failed evidence retained. Packaging now resolves the repo source path before making it study-relative. No strategy/parameter/result/application change. Run the fresh fixed-HEAD packet and consult its actual VERIFIED.json; tests are not profit proof. Forward20-entry review and Production noninterference remain unchanged.

## November 2 — E01 final source identity

E01 native feature9dd4881, research freeze cbbdebb, results c6537c6: all pushed on the same branch, not merged/deployed. Read `docs/EXPIRY_RESEARCH_E01.md/json` and E01 README/VERIFICATION/IDENTITY. Final fixed-SHA skill consistency packet is generated after this handoff under study `_local/evidence-report-final/`; consult its actual VERIFIED.json, not a retrospective preregistration claim. Source guard remains strict; all696 original source bytes and30 inputs retained. Productiond52642f/start03:29:35Z unchanged. Remaining20 fresh paired entries (at least5 per index), coverage and settlement evidence; no further eight-date tuning.

## November 2 — E01 expiry handover

- Read `EXPIRY_RESEARCH_E01.md/json` and E01 README/VERIFICATION/IDENTITY. CE01 is a separate new-day paper shadow, fixed30% premium stop on C's exact saved entry. Parent ID plus quantity/contract/fee/risk identity required. Main expiry-v3 A/B/C and N11 unchanged; no extra quote call or per-trade shadow delivery.
- Toggle default true; false gates new copies only. Existing CE01 exits remain managed. No migration/.env change. No old-day enrollment; optional insertion failure preserves main C. No Production edit/restart/deploy/order/capital/2022/download.
- Historical8/95-leg parity;80 frozen research cases;48 successive native engineering comparisons; final audit128 cases/506 legs/974 depth-price checks/426 budgets passed.95 affected tests plus28 final binding/summary tests,11 research tests. Atlas292 regenerated.
- E01 modeled net11,095.17 versus6,548.10, worst-1,000.15 versus-1,427, P&L drawdown2,100.73 versus4,520.04. Both adverse/raw-clock checks and neighbours support30; PAIR30 rejected. Ex-best STILL-2,685.57, SENSEX negative, auction/settlement assumptions retained. Not profitability proof.
- Active source cbbdebb and results c6537c6; all696 original sources archived. App integration source/commit recorded separately; no silent re-freeze. Final fixed-SHA private skill packet follows commit handoff, consistency only. Owner dirty slices preserved. Productiond52642f and unchanged engine start03:29:35Z.
- Remaining:20 fresh paired entries, at least5 per index, and coverage/actual depth/settlement provenance before review. No automatic promotion or more tuning eight seen dates. All four annual regular-FNO exports lack same-day expiry options;1-minute candles alone cannot recreate native timing/depth.

## November 2 — E01 round1 complete, native integration next

- Source cbbdebb;80 cases (8 controls+48 ordinary variants+24 adverse),72 new runs156.92s. CSTOP30 is the only accepted primary; both neighbours support it. PAIR30 fails and stays rejected. No post-score threshold/source change.
- Current-v3 comparison: net6,548.10 to11,095.17; worst-1,427 to-1,000.15; P&L drawdown4,520.04 to2,100.73. Without best still-2,685.57. Only8 seen sessions; auction/settlement limits retained.
- Independent290 primary legs,560 depth/price checks,240 full-premium admissions;63 native+11 research tests passed. Historical8/95-leg source parity intact. Original696 source hashes archived before integration.
- Next implement/test CE01 paper-only with exact16-case native parity, old-state/toggle/open-exit/quote-call safety. No Production/N11/real-order/money/size change or new download/2022 access.

## November 2 — E01 expiry pre-score checkpoint

- Dev base6d6caf7, same branch; Productiond52642f read-only, engine start2026-11-02T03:29:35.254673416Z unchanged. Export used ro source volume,network-none,read-only root,0.5CPU/256MiB,writing only Dev.
- Eight sessions/95 historical position legs: money/events parity, one legitimate DEFAULT0 column adaptation; Oct6 raw index clocks unavailable. All native current-v3 controls complete.63 existing expiry tests and11 new pass; atlas292 unchanged.
- Active freeze-round1-v2:696 source/config entries and30 evidence inputs; explicit budget/NFO/BFO fee settings bound. First uncommitted draft and failed adapter attempts retained; no candidate score before freeze. All four sealed yearly regular-F&O exports have zero zero-day option rows.
- Pending finite exit comparison, independent audits, optional separately frozen round2 and paper-only integration if accepted. No app/env/migration/order/message/Production/restart/deploy/2022 change; owner dirty slices retained.

## November 2 — N11T second lot built in Dev

**Production's paper book can't use the second lot as it stands (read Nov 2, about 14:15 IST, Production d52642f).** Both paper books' closes total -33,844 since July, nearly all before N11, so equity is about Rs 2,16,156: 13.54% below its Rs 2,50,000 peak, stance 0.25x, and about Rs 3,656 above the 15% floor of Rs 2,12,500. At 0.25x the limit is Rs 1,562.50, so a second lot needs an option at or under about Rs 48, or a stop within about 9 points at delta 0.5. N11's own two lots and its earned lot are just as rare. Research's figures start each year from a fresh Rs 2.5 lakh at full size, so this isn't the test those figures describe. Under the floor, paper entries stop and paper can't trade back; the real-money test, which only buys what paper just bought, would stop too. A fresh start for N11's paper book is the owner's call, because the 15% halt is theirs. Not built. **N11's first live day:** three signals, each at one lot because of the stance, all stopped, -4,298 before the assumed extra cost; two-strike halt at 12:32; no errors; the paper record took all three. None qualified for a second lot at 0.25x. At full size the first (Rs 161.90) would have, adding about -2,474.

**N11T's second lot is built in Dev, on the owner's word, and isn't deployed; Production stays d52642f without it.** The owner allowed it on paper and left the amount to the agent: **Rs 6,250 at k 1.75**, not the first study's Rs 7,500 (frozen at ec1202d, `PLAN_FINAL.md`). A NIFTY paper trade N11 takes at one lot may take a second when N11 allows two lots, the last 20 paper trades made money, and either two lots at 25% fit the budget or 1.75 x delta x the stop fits the limit's points. The backstop keeps the whole trade inside the limit, fees and stress included. +2,74,745 against N11's +2,55,365, worst day -5,641, worst trade -4,559, fall 6.89%, all 11 checks pass. Limits: all years seen, chosen after reading the map, the top three trades earn +18,633 of +22,228, six of 11 in January 2025, 0.615 on 55 books. The random test's 9.7% pass can't count as evidence: the amount was chosen knowing which trades it leaves out. **Engine parity:** `parity_final.py` compares `fno_n11.second_lot` at all 696 planned entries over four years and all nine backstops: zero mismatches, yearly nets equal to the frozen panel's. The live path hasn't met a real signal.

- **Verification:** the full engine suite in two capped halves, 5,973 passed and 4 skipped, including `tests/test_fno_n11_second_lot.py` (31). `test_scheduler_closures_invoke.py::test_a_tick_that_waited_for_the_fast_exit_skips_when_another_tick_ran_meanwhile` failed once with both halves running at once and passed alone three times and in the rerun: it counts ticks by timing, and this change doesn't touch the scheduler. `test_n11t_final.py` 4 passed; `audit_final.py` passed on all four years; `score_final.py` wrote `results-final.json`.
- **Config and migration impact:** new `FNO_N11_TOLERANCE_ENABLED` (true), `FNO_N11_TOLERANCE_RUPEES` (6250), `FNO_N11_TOLERANCE_STOP_FACTOR` (1.75); new table `fno_n11_second_lot`. No `.env` change. **State:** Dev and pushed. Not merged, not deployed.
- **Real money:** `fno_live_test` reads only the contract from the paper entry, buys one lot, sets its own 25% stop. Indirectly, a second lot uses paper's open-premium room, so a later paper entry can be refused and the real test wouldn't mirror it.
- **Errors recorded:** the first plan's words differed from its code on fees and on when the stop check applies; the first audit counted two stance trades as the tolerance's. All in the report, section 8.
- **Environment limits:** seen years, candle model, assumed extra cost, no SENSEX or expiry-day test. Not a profitability claim.

## November 2 — N11 deployed, N11T researched

**N11 is live on paper in Production at d52642f, deployed Nov 2 at 08:59 IST, on the owner's instruction (PR #126).** Real money off. `verify_deployment.py` passed for all three services; receipt in `sentinel-operations/release-receipts/`. The first day read ADX 32.8 and volatility 1.22 of usual, sent its notes, and logged no errors through 11:21 IST with no signal yet. **Engine parity:** `2026-11-02-fno-n11/parity_engine.py` replays all four years with the engine's live `n11_signal` and lot ceiling beside research's: 188,455 ticks, all 1,505 signal ticks and 696 ceilings identical, zero mismatches. 460 stand-aside ticks differ by design: the engine refuses one step later, in `_try_entry_for_leg`. The engine's earned lot and paper record are pinned by unit tests, not by this replay. **The runbook's after-hours data backup wasn't taken,** for time: the migration only adds two tables. **N11T (research, not deployed):** the owner allows up to Rs 7,500 under conditions the agent chooses. A second lot on a trade N11 already takes at one lot, when volatility is at or above usual, the last 20 paper trades made money, no loss is realised today, and 1.75 x delta x the stop fits; the backstop keeps the whole trade inside Rs 7,500. +2,72,123 against N11's +2,55,365, worst day -5,863, fall 6.89%, all 10 checks pass. Frozen at 0e684b6. The placebo failed: random picks beat it 23.8% of the time, against a 10% limit; three trades supply all of its gain; 0.619 on its 53 books.

- **Verification:** N11T: `test_n11t.py` 13 passed; `audit_n11t.py` passed on all four years: money, prices against raw quotes, and each raised trade's conditions by its own code. N11 engine: `tests/test_fno_n11.py` and the full engine suite passed before merge.
- **Config and migration impact:** N11T none. N11: `FNO_BOOK` default N11, new `FNO_N11_*` settings, tables `fno_n11_paper` and `fno_n11_gate`. No `.env` change. **State:** Production d52642f; Dev ahead by documents and research only.
- **Errors recorded:** N11T's frozen code let fees and stress sit on top of Rs 7,500 on 5 of 16 raised trades, against its plan; `n11t_strict.py` follows the plan with the same result to the rupee. The screens before it had faults of my own design, disclosed in the report.
- **Environment limits:** seen years, candle model, assumed extra cost, no SENSEX or expiry-day test of N11. If the owner turns on the real-money test, it follows N11's entries at one lot with no earned lot. Not a profitability claim.

## November 2 — N11 in the engine: paper main book

**N11 is the paper F&O main book (`FNO_BOOK=N11`), the owner's call, Nov 2.** `fno_book.n11_signal`: a trending day (yesterday's ADX at or above 30) runs SHIPPED, OR20, EFF with its retest, TPB; a sideways day only the put pullback, none from 14:00; the stretched-entry check stays. EFF and OR20 trail at 2 ATR; EFF's soft clock drops to 30 minutes on a stalled, losing option. `fno_n11`: two lots only at or above usual volatility, one lot after a realised loss today, the stand-aside (below 0.9 of usual volatility AND the last 20 one-lot paper trades sum to zero or less), the honest earned lot (`N11_ADD`, paper book only, its own position, never moves the held lots' stops), and the `fno_n11_paper` record of every NIFTY signal at one lot, seeded with research's last 22 results through Oct 23, 2026. **Shadows:** a daily line sets the same paper signals at N08's sizes and at size by volatility (N09 to N10.1), with their reserves, floors and earned lots not modelled; `fno_shadow`'s variants and the forward panels keep running. A full forward replay of N08 to N10.1 isn't built. The real-money test is its own switch, off today, and if it is turned on it follows N11's entries at one lot with no earned lot.

- **Verification:** `tests/test_fno_n11.py` pins the rules against research's own rule files on random inputs: the retest state machine, EFF's clock, the charges, the stand-aside, the volatility reading. It also runs the earned lot end to end on the real risk tables. The full engine suite's result is in the commit message.
- **Config and migration impact:** default `FNO_BOOK` is now N11, with `FNO_N11_*` settings. New tables `fno_n11_paper` and `fno_n11_gate`, created on first use. No `.env` change. Positions carry `N11_*` labels, so older positions keep their exits.
- **Known differences from research:** a restart loses a waiting EFF retest; the earned lot is a separate position row and its cash counts when it closes, not with the held lots, though its loss counts as no strike and sets no re-entry level; the paper record's evidence has nothing for Oct 29-30. No full day-by-day parity replay has been run yet.
- **Environment limits:** paper only. Every number behind N11 is a seen-year research result, and one honest check failed. Not a profitability claim.

## November 2 — N11: the stand-aside and the honest earned lot

**N11 beats N08, N09, N09.1, N10 and N10.1 on the seen years, and all 12 of its checks pass; one honest check failed, and its lead over N10 retry is entirely 2023.** Fresh Rs 2.5 lakh, four years: N11 +2,55,365 (-11,537 / 93,256 / 53,095 / 1,20,551), against N10 retry +2,33,275. Worst day -5,641 against -6,127, biggest yearly fall 6.89% against 13.13%, double cost +1,99,622 against +1,68,672, one account Rs 5,18,305 against Rs 4,27,440, moving 0.42% across cost levels 195-205. N11 = N08's entries and exits, N09.1's size by volatility, one lot after a realised loss today, a stand-aside (yesterday's ATR% under 0.9 of its usual level AND the last 20 one-lot paper trades sum to zero or less) and an honest earned lot (first observation at or past +1R on a two-lot trade where the held lots' expected loss at their current stop plus the new lot's whole backstop fits Rs 5,000; the held lots' stops never move). No reserve, no WATCH, so the live 15% stop needs no change. **The limits:** 2024-26 N11 2,66,902 against N10 retry 2,66,174. Hide 2023 and the stand-aside wouldn't be chosen; outside 2023 a losing paper record doesn't predict losses. The earned lot is chosen with any year hidden and earns on each, though it hurts random entries every year. Check 17, the family's overfitting estimate, failed at 0.893 against a limit of 0.5; a joint week shuffle gives the same, so it's the plateau, and history can't choose among the variants. 159 books since N08: 0.313.

- **Verification:** with every N11 path on and nothing changed, saved N08, N09.1 VOL_CLOCK and N10 retry come back trade for trade on all four years (`parity-*.json`). `audit_n11.py`: 364 trade records' money, 794 prices against raw quotes, all 33 earned lots' minutes walked for missed stops, the volatility and paper readings recomputed by their own code with no real entry in the state, one lot on below-usual days and after a loss, held lots identical with and without the add. `test_n11.py` 28 passed. Atlas regenerated: 291 modules, no diff. No engine file changed, so the engine suite wasn't run.
- **Config and migration impact:** none. **State:** Dev, pushed, not deployed; Production c97cb8c, PR #126 open.
- **Errors recorded (`docs/research/simulation/2026-11-02-fno-n11/SOURCE_CORRECTION.md`):** check 17 failed; the stand-aside rests on one year and sits near a cliff at a line of 1.05; the stress test reuses 2023; 79 books were tried with all four years in view; `PLAN.md` counts 66 screen books where the real count is 67. First results are kept.
- **Environment limits:** candle model, lot 65, assumed extra cost, nearest weekly only, no expiry days. N11 isn't in the engine and doesn't apply to the Rs 12,500-15,000 real-money test. Not a profitability claim.

## November 2 — N10.1 final delivery identity

- Results/audits b3ef494, source c567f8e, controls f4f92f2; all pushed. Canonical report FNO_RESEARCH_N101.md/json; study IDENTITY resolves book/results/source. Both economic-superiority screens fail.
- 80 executions/100 focused tests and all independent checks complete. No runtime/env/migration/live money/size/halt/authority/Production/order/message/restart/deploy/2022 change. Original owner diff verified identical after removing Git hunk offsets; all application paths unchanged from 7bbfb89.
- Remaining concrete work is below: cash-settlement WATCH peak, isolated predeclared forward recorder and honest costs/coverage, original 2022 exam plus separately frozen new-arm supplement. Final fixed-SHA private skill packet is post-run consistency only; no replay worker remains.

## November 2 — N10.1 completed and independently reconciled

- Read FNO_RESEARCH_N101.md/json and the study README/VERIFICATION/IDENTITY. Both frozen economic-superiority screens FAIL. N10 retry remains a seen-data research reference. WATCH_FLAT 233,275 equals its annual net but is worse under some cost/account tests; PREMIUM_LOCK 201,588 is not promoted.
- Exactly 80 executions: 16 exact controls/856 old trades, 16 candidate annual/cost, 48 continuous year slices. All 12 replay children exit 0; max two workers. 100 focused tests; atlas regenerated 291/no diff; no full-suite claim.
- Independent 4,125 financial lifecycles, 8,608 modeled quote prices, 3,914 admissions, 71 funded additions/observed stop lifecycles, 6,066 cash identities and 76 terminal snapshots. WATCH peak checks include carried history: 35 release checks, no wrong peak/bound breach. 18 terminal peak lags explicitly retained, not silently normalized.
- First carry audit failures are CHECKER_CORRECTION: exact 203.975 stress was wrongly reconstructed from a rounded 203.97 display. Corrected checker, not cost/policy/results or cash tolerance. Original failure/source retained. Frozen c567f8e trading/config/input bytes unchanged; controls f4f92f2.
- Production c97cb8c still running at original 2026-11-01T01:41:39.3519856Z start; API 200. No app/env/migration/halt/authority/capital/lot/order/message/restart/deploy/task registration/2022 access. Owner dirt preserved; all replay workers finished.
- Remaining: settlement-driven WATCH peak before integration, predeclared keyed forward shadows/real cost evidence, separately frozen 2022 examination after owner acquisition. No further same-year tuning in this round. Final results identity and fixed-SHA evidence packet follow.

## November 2 — N10.1 baseline checkpoint

- Source c567f8e frozen before scoring;16 exact controls/856 economic records pass. Control child commands2023/24/25/26 exit0 at95.81/80.09/87.00/73.47seconds.
-94 distinct focused tests pass; no full-suite claim; atlas291 unchanged. Source/inputs remain bound; no app/env/authority/live stop/money/lot/Production/restart/order/message/deploy/2022 change.
- Remaining16 candidate annuals/48 carry slices, full independent audit and frozen verdict. N10 risk-proxy diagnosis is not extra realized loss; preserve its original results and2022 exam. Owner dirty slices retained.

## November 2 — N10.1 pre-score slice

- Plan/source/config/freeze under2026-11-02-fno-n101;974 sources/1004 frozen cached inputs and old receipts;80 declared annual executions; no candidate scored.
-21 new focused tests plus49 existing N10 tests pass; atlas regenerated291/no diff. Two pre-freeze test failures corrected: reject zero quantity before division; use a valid funded floor in reserve-refusal fixture. No score or policy change resulted.
- Productionc97cb8c engine running, original2026-11-01T01:41:39.3519856Z start unchanged; two workers maximum/6GB host memory free. Owner dirty doc slices retained.
- No app/env/migration/live halt/lot/capital/order/message/restart/deploy/2022 change. Pending exact controls, finite comparison, independent audit/results/handoff.

## November 2 — N10: earned lot, account comeback, N09.1's cliff

**N10 is better than N09.1 on the same seen years; whether it beats N08's profit depends on one rule that the plan didn't state.** Fresh Rs 2.5 lakh, four years: N08 +2,02,284, N09.1 +1,90,218, N10 strict +1,98,484, N10 with retry +2,33,275; worst day -9,720, -6,127, -6,127, -6,127. Round one (the second lot earned at +1R in place of the entry lot) failed: best at the frozen checks +2,14,484, the add hurts random entries every year. **N09.1's one-account Rs 3,84,310 sits on a cliff:** decided by Rs 18.45 on Jan 1, 2024; at extra cost 199 or 202 instead of 200 it ends near Rs 2.17 lakh. WATCH fixes it: when no lot can be funded the floor may drop by 5% of the best equity, only if the last 20 paper trades made money and 20 have closed since the last step, never under 75% of the best. N10 one account Rs 4.27-4.72 lakh at nine cost levels, never stuck; 256 orderings: worst 1,90,822 against N09.1's floor 2,15,291 and a restart's 1,30,136, below start 13 against 50. THIRD: one earned lot at +1R only on a two-lot trade, planned risk at most Rs 5,000. The frozen code retries while the trade stays above +1R and passes all ten checks; the plan said "first reaches", and read that way N10 fails check 1 by Rs 3,800. Overfitting estimate 0.381 on 89 books.

- **Verification:** with every N10 path on and nothing changed, saved N08 and N09.1 CUSHION come back trade for trade on all four years (`parity-*.json`); the add out of reach equals one lot. `audit_n10b.py`: 421 trade records' money, 886 prices against raw quotes, every earned lot's minutes walked for missed stops, the reserve at every entry, WATCH's evidence from exits strictly before each slice. `test_n10.py` 28 and `test_n10b.py` 21 passed. Atlas unchanged. No engine file changed, so the engine suite wasn't run.
- **Config and migration impact:** none. **State:** Dev, pushed, not deployed; Production c97cb8c, PR #126 open.
- **Errors recorded (`docs/research/simulation/2026-11-01-fno-n10/SOURCE_CORRECTION.md`):** the code retried where the plan said "first reaches"; THIRD's two limits came from looking; round two's checks 3 and 4 were looser and said why before scoring; the frozen 10% cliff test didn't show the cliff; WATCH fired once with Rs 32,554 free; the printed overfitting score held duplicates. First results are kept. Round one's failure stands.
- **Environment limits:** candle model, lot 65, assumed extra cost, nearest weekly only. All four years are seen and round two was designed after reading round one. N10 can't apply to the Rs 12,500-15,000 real-money test. Not a profitability claim.

## November 1 — N09.1 final commit identity

- Results/independent audit72ccf6c pushed; source4245670, controls c5351a7, explicit post-score snapshot correctionc6bbcb9. Canonical IDENTITY and FNO_RESEARCH_N091.md/json resolve every book/key.
- Risk screen PASS/profit screen FAIL, all seen/unqualified/not deployed; N08 remains aggregate-profit reference.60 unique books+24 exact repair reruns/55 focused/all financial/floor/state/5596 price checks complete; original failures and old studies retained.
- No app/env/migration/real money/lot authority/Production/order/message/restart/deploy/2022 changes. Original Productionc97cb8c/engine start/HTTP200 unchanged. Owner dirt preserved, workers finished. Next predeclared forward shadows/actual-cost receipts; final fixed-SHA post-run skill packet is consistency only.

## November 1 — N09.1 complete and independently reconciled

- Canonical N091_CUSHION_VOL_CLOCK / primary CUSHION at FNO_RESEARCH_N091.md/json.94.0% N08 modeled annual profit retained,37.0% smaller worst day,13.13% worst annual closed fall. Risk screen PASS/profit screen FAIL; N08 remains profit reference.2023 loss/2025 higher fall/all-seen limits explicit.
-60 unique annuals+24 exact snapshot-repair executions;12 exact controls/675 old lifecycles;55 focused passed;2798 financial/1571 immutable budget admissions/1904 budget decisions/846 funded full-loss/1179 floor-clock/32 state checks;5596 model prices. Atlas291 unchanged.
- Original source4245670, controlsc5351a7, post-score state correctionc6bbcb9; original failure/freeze/results retained, unchanged trading ASTs and24 exact economic plus full decision-receipt matches. Checker-only two-decimal opening precision documented separately.
- Productionc97cb8c/engine start unchanged/HTTP200. No application/env/migration/authority/money/lot/restart/deploy/order/message/2022 changes. Owner dirty files/doc slices retained. Remaining prospective keyed shadows/real-cost receipts/untouched-history contract; no automatic live restart or capital increase. At15000 the funded floor leaves2250, so this is not the small live trial's policy.

## November 1 — N09.1 snapshot bug caught and corrected

- First full audit FAILED: fresh independent year terminal state overwritten by same-policy later year. Original economic results/admission receipts and unique continuous states preserved.
- Post-score SOURCE_CORRECTION plus freeze-v2, not retrospective preregistration. All actual trading ASTs/rules unchanged. Window-scoped state keys and carry-only alias; regression verifies two fresh windows retain their own cash.
-55 focused passed (44research/11native), atlas291.24 mechanical reruns require exact old trades AND admissions; then re-run full independent audit before claiming completion. No runtime/Production/config/risk/lot/money changes.

## November 1 — N09.1 baseline parity complete

- Pre-score source4245670;12 exact annual controls/675 trades;54 focused passed, atlas291 unchanged.
- Corrected causal256-path fixed-one-lot stress diagnostic retained beside original N09 evidence. Automatic restart still has large downside; cash-backed floor has clear opportunity costs. No profitability/probability/deployment inference.
- Primary/cost/continuity runs and independent60-book financial/admission/floor/price/clock audit still pending. All source/input freezes remain unchanged; no2022 or broker calls; Production untouched.

## November 1 — N09.1 source and finite hypotheses frozen

- Plan/source/config at docs/research/simulation/2026-11-01-fno-n091; exactly VOL_CLOCK and CUSHION,60 declared annuals, all four years seen. No new state-router/confirmation/option search.
- Pre-score verification43 focused passed; atlas291 unchanged;945 source/972 cached input and old receipt hashes. Original N08/N09 documents/results/source preserved. Synthetic regression prevents current-trade paper P&L deciding its own restart entry.
- Remaining exact12 controls,8 primary/24 cost/16 continuity annuals; independent cash/cost/immutable admission/full-loss reserve/state/cause clocks and256 repeated-year proxies; record failures and opportunity costs.
- Dev research only, no app/env/migration/live stop/cash/lot authority/Production/restart/deploy/order/message changes; no2022/Breeze access.

## November 1 — N09: no challenger beat N08; restart measured

**No new entry, exit, option choice or added strategy beat N08.** One lot, brakes off, four years, N08 +1,17,877: one-bar confirmation +49,318, structure exit +1,17,814, delta 0.65 +82,083, delta 0.75 +53,331, N08 + noise-area -32,262. 48 of 50 older strategies lost on 2023, and none qualifies as a complement. N09A (N08 without the morning two-lot rule, composed by the frozen rule) +1,58,946 against +2,02,284: fails. N09B (N08's decisions, two lots only when yesterday's daily ATR % is at or above its 250-session median, restart when the last 20 paper trades made money) ends one account at Rs 4,10,542 against the required 4,14,803, and its fall is 15.24% against 15.08%: narrowly fails. **One account from Jan 2023:** N08 as it stands Rs 2,12,419; with that restart Rs 4,36,635, which passes its checks. Whole-year stress, one lot, 256 orderings: helps 55, hurts 11, largest cost Rs 83,578. Corrected overfitting estimate 0.487, about what random books score (0.51-0.55).

- **Verification:** every N09 code path with nothing on equals N08 trade for trade on all four years; the runs reproduce stored N07, N08 and EX|MAIN figures; `test_n09.py` 15 and `test_n09_scoring.py` 8 passed; `audit_account.py` recomputes the accounts from raw trades; atlas unchanged.
- **Config and migration impact:** none. **State:** Dev, pushed, not deployed; Production c97cb8c, PR #126 open.
- **Errors recorded (`docs/research/simulation/2026-11-01-fno-n09/SOURCE_CORRECTION.md`):** noise-area books first left the profit lock on; first overfitting score 0.031 counted cost-stress books; a broken commit before the freeze. First results are kept.
- **Environment limits:** candle model, lot 65, assumed extra cost, nearest weekly only, the 52 cut requests unrepaired (one N08 trade touched). All four years are seen, and the supplement is post-hoc. Not a profitability claim.

## November 1 — N08 failed its frozen 2023 test

N08 is N07 with EFF and OR20 trailing at 2 ATR, low-day TPB at up to two lots before 12:00 and none from 14:00, and nothing above two lots. It **failed its frozen test**: 2023 net -Rs 37,581 (N07 -37,719), not positive every year. Fresh Rs 2.5 lakh a year: 2023 -37,581, 2024 +76,294, 2025 +58,647, 2026 +1,04,924, four years +2,02,284 (N07 +1,49,421, N04 +1,44,294, N05 +1,31,739, N03 +1,22,633). Paired weekly t against N07: 2023 alone 0.01. N08 stays a seen-year lead.

- **Verification:** N03, N04, N05 and N07 trade-for-trade parity on 2024-26; N08 code paths with nothing on equal N07; 2023 route on sealed 2025 data from an empty folder equals stored results; `test_n08.py` 42 passed; `data-binding-2023.json` committed before replay; the corrected run has trend readings on all 245 sessions.
- **Config and migration impact:** none. **State:** Dev, pushed, not deployed; Production c97cb8c, PR #126 open.
- **Error recorded:** the first 2023 run read 2024's daily bars and is kept as invalid; the books and rule did not change.
- **Environment limits:** candle model, lot 65, assumed extra cost, the 52 cut requests unrepaired on 2024-26. Not a profitability claim.

## November 1 — N07 final handoff identity

- Results/reportbb50e6f pushed; source3ec8503/correctione67fd64 activev2 pre-score. READ FNO_RESEARCH_FAILURES_N07 md/json. Premium-aware N07 improves N05 each year but sacrifices2025 N04 profit/DD; ZERO strict primary passes, no live/size qualification. Both new arms redundant on observed paths; zero-extra-stress equals N04. Preserve prior four identities.
-110 focused checks,45 annual books/18 exact controls,2545 closes/5090 prices/345 independently checked exit lifecycles complete; final research99passed. Preflight-only failure/v1 retained transparently.
- Next prospective shadow/actual cost receipts; event/green-to-red retention separate future frozen work.2023 deferred, no app/Production/env/risk/lot/order/message/deploy/restart/money change. Owner slices retained; all workers finished; fixed-SHA helper packet consistency only.

## November 1 — N07 failure anatomy/repairs complete

- READ FNO_RESEARCH_FAILURES_N07 md/json and study README/VERIFICATION. New premium-aware research lead57,982/52,023/77,135, annual closed falls2.16/4.77/2.76%; improves N05 each year but sacrifices2025 N04 net2028/extra0.12percentage-pointfall. ZERO strict primary passes; no size/deploy qualification. Preserve all four prior checkpoint records.
- 45 annual books/18 exact controls/110 focused tests;2545 closes/5090 prices/345 retests+first exits/17213 observations/478 structure reviews and independent cash/stat checks pass. Both candidate arms identical observed paths, not independent successes; no-extra-stress matches N04.699 input checks reused, not freshly counted. Original preflight failure/v1 freeze retained; source3ec8503/correctione67fd64/activev2 precede candidate scores, trading AST/rules unchanged.
- Next predeclared prospective N04/N05/N07 shadows and real authorized cost/cash evidence. Event/profit-giveback research separate future hypotheses, no hindsight date/peak rules.2023 deferred, risk/caps unchanged.
- Productionc97cb8c healthy/HTTP200/start unchanged, atlas291/no diff, no app/env/migration/deploy/restart/order/Telegram/money changes; owner slices retained. All workers complete; final fixed-SHA post-run packet is consistency only.

## November 1 — N07 preflight correction preserved before candidate results

- SOURCE_CORRECTION.json: zero candidate evaluations before correction; original freeze/failure retained. __main__ duplicate import fixed by direct committed receipt/hash verification. All trading function ASTs/config/rules/18 controls unchanged.
- Active freeze-v2.json,110 focused checks including real CLI; atlas291/no diff. Proceed with frozen two hypotheses/diagnostics; no strategy tuning/size/Production/2023 change.

## November 1 — N07 static controls checked; repair scores still pending

- Source3ec8503 pre-score; control-parity.json verifies18 exact NORMAL/ONE annual controls.109 focused tests passed, atlas291/no diff.
- Read diagnosis/failure-explanation/resizing-attribution. N04 static policy differs from selector; all29 selected N04 entries traced to prior labels. Stress-cost assumptions affect early exit eligibility; benefit and opportunity cost both retained.
- Next12 repair candidate+15 no-extra-stress diagnostic annuals and independent financial/path/statistical checks. Only two NORMAL stressed arms primary; no grid/size/deadline/Production/2023 change. Earlier checkpoint records/owner slices unchanged.

## November 1 — N07 diagnosis/source frozen; candidate scores pending

- Read study PLAN/configuration/diagnosis under docs/research/simulation/2026-11-01-fno-failure-anatomy. N04 static failure and N06 switching are separate; no N04 selection2024. Positive-premium2024 cuts driven net-negative by synthetic stress; removing them has opportunity cost.
- Two fixed exit hypotheses, no grid/size increase.98 research tests pass; atlas291/no diff.18 exact annual controls required before12 candidate+15 cost diagnostics (45total); only two NORMAL-stressed primary candidates.
- Next independent entry/exit/fee/cash/trace/selection/statistic audit, complete results/report and successor docs; all seen data, no qualification. Preserve N03/N04/N05/N06 checkpoint records and unrelated owner slices.
- Productionc97cb8c healthy/start unchanged; no app/env/migration/order/message/cash/cap/restart/deploy change,2023 deferred. Rollback stops research workers only.

## November 1 — N06 final handoff identity

- Results/report4525278 pushed; sourcea5b2d7c/model5c74b47 pre-score. Read FNO_RESEARCH_SELECTOR_N06 md/json and study README/VERIFICATION. All18 annual experiments/109 focused checks plus independent cash/price/exit/causality/statistics checks complete. ZERO passing selectors, no size/cap/Production change.
- Preserve N03/N04/N05 checkpoints. Past-only mechanics are not profitable-switching proof; next predeclared fresh keyed shadows/quote paths/actual authorized execution costs. Current real-fill-cost evidence unavailable.2023 deferred, sizing conditional later.
- Productionc97cb8c remains healthy/API200/start unchanged; no restarts/deployment/env/order/message/money changes. Owner dirt retained. Final fixed-SHA helper packet follows without another source commit; consistency packaging is not qualification.

## November 1 — N06 complete; no profitable switch or larger-size qualification

- READ separate FNO_RESEARCH_SELECTOR_N06 md/json and study README/VERIFICATION. Sourcea5b2d7c, models5c74b47 committed before scores. All18 annual experiments complete (12 exact controls+6 candidates);109 focused checks and independent financial/price/trace/retest/exit/selection/statistical reconciliations pass.911 closes/1822 prices/1398 choices; prior699 input checks reused, not re-counted.
- MAIN_ANCHOR13,735/3,809/55,291, worst annual closed fall8.55%; STRUCT_ANCHOR unchanged structural reference57,243/50,726/61,496,5.00%. ZERO acceptance passes. Keep all three old checkpoint identities; no ref/benchmark/sample/cap substitution.
- Checker-only2026 calendar-block assumption corrected with failure retained in CHECKER_CORRECTION.md; actual source/scores unchanged. Real execution costs remain unavailable from paper-only inventory.
- Remaining: predeclared fresh keyed shadow outcomes and quote-path coverage for every saved policy; separately authorized actual fill/charge/cash reconciliation.2023 deferred, no sizing/real order/deploy authority.
- Dev research/docs pushed; Productionc97cb8c healthy/HTTP200/engine start unchanged, no edits/restarts/env/cash/lot/order/Telegram/migration changes. Atlas291/no diff, unrelated owner slices retained. Fixed-SHA post-run packet after identity handoff checks consistency only.

## November 1 — N06 candidate decision manifest committed before scoring

- Source a5b2d7c; all12 annual static controls match exactly,109 focused checks pass.
- decision-manifest.json binds699 daily choices per selector;4194 evidence models and1398 choices independently verified as prior-closed-label only. STRUCT_ANCHOR has no supported switch; retain that result.
- Next: six candidate annual cash replays, independent18-book financial/price/entry/exit/trace/statistical reconciliation, concrete full outcome/remaining-work documentation. No parameter retuning or new lots.
- Reused699 input checks labelled honestly. Production inventory is paper-only/actual-cost evidence unavailable; no Production restart/edit/order/message,2023 deferred. Original three checkpoint records unchanged.

## November 1 — N06 source/config/input freeze, candidate work not yet scored

- Plan: docs/research/simulation/2026-11-01-fno-variant-selector/PLAN.md.92 research tests passed; atlas regenerated291/no diff; native exit checks still required.
- Next: reproduce12 exact static annual controls, hash/commit699 past-only daily decisions, replay6 candidate annual books, independently reconcile prices/fees/clock/trace/selection/statistics and publish failures as well as gains.
- Production read-only inventory:51 closed paper positions only; no live execution events/runs. Actual cost qualification unavailable.33 quote days throughOct30;3 exit files throughOct29. Services healthy/checkoutc97cb8c; no writes/restarts/deployment/orders/messages.
- Keep THREE checkpoint records unchanged,2023 deferred, normal2/3 caps/LOW TPB1 and all cash/risk budgets intact. No claim of proven switching or known winning trades.

## November 1 — N05 final identity and three-way successor checkpoint

- FIRST READ docs/FNO_RESEARCH_PROGRESS.md/json plus FNO_RESEARCH_REFERENCE.md/json and FNO_RESEARCH_CHALLENGERS.md/json. Keep original BALANCED_RETEST_N03, higher-total/lower-worst-fall BALANCED_RETEST_STALL_N04 and new all-year original-reference improvement STRUCTURAL_RETEST_N05. All unqualified/research-only/not deployed; no silent replacement or claim that a trade is known to win.
- Results/report **59d4fb1**, pushed; pre-score sourcef11544c. Canonical docs/research/simulation/2026-11-01-fno-stall-refinement/README.md and root results.json; commands/limits VERIFICATION.md. STRUCT30 net57,243/50,726/61,496, falls2.16/5.00/2.77%; same169 original economic admissions/non-EFF lifecycles, only6 smaller losing exits improve1051/636/7344. Both old adverse2024 early-review recoveries retained by original level still holding. DELAY45 net56,192/50,538/62,195. Neither beats BOTH saved references under frozen profit/no-extra-DD primary objective; t−1.03/p0.7374 vsSTALL fails, secondary t2.01/2.05 vsBASE is not a substituted pass.
-124 focused tests,27 fresh annual books,15 exact old controls,1,464 economic/trace identities,2,928 archive prices,184 retest paths,138 first-exit lifecycles/6,868 observations/293 structure reviews, and independent27 cash paths/9 weekly vectors/two resampling tests verify. Prior699 input checks reused by exact hashes, not claimed fresh. No source/parameter tuning after outcomes, no unresolved/financial/clock/memo/identity errors. Source and both reference records remain unchanged.
- Static exit-refinement plan slice complete. Remaining: prospective execution/cost evidence and separately frozen past-only variant selection with MAIN explicit/closed labels/calibration guards;2023 option exam deferred until requested. Larger-size research is conditional later, not unlocked by6 reduced losses: bounded within unchanged cash/per-trade/daily/portfolio budgets, same-cap/equal-risk controls and full-premium/gap/spread/concentration/ruin stress. No unlimited lots, risk-budget expansion or promised future drawdown ceiling. Orchestration mechanics tested; profitable switching still NOT proven.
- Dev research/docs only; no application/env/config/migration/Production/money/lot/order/message/restart/deployment change. Production sampled HTTP200/checkoutc97cb8c unchanged, unrelated dirt retained. All research workers finished; rollback stops research workers only. Post-run helper packet follows at this fixed handoff SHA; consistency packaging is not preregistration/profit proof. No Production rollback.


## November 1 — N05 complete: structural review improves original reference, sizing unchanged

- FIRST READ docs/FNO_RESEARCH_PROGRESS.md/json plus FNO_RESEARCH_REFERENCE.md/json and FNO_RESEARCH_CHALLENGERS.md/json. Preserve THREE identities: original BALANCED_RETEST_N03 (56,192/50,090/54,153); higher-total/lower-worst-fall BALANCED_RETEST_STALL_N04 (51,303/54,051/77,135); new all-year original-reference improvement STRUCTURAL_RETEST_N05 (57,243/50,726/61,496). All seen-data/unqualified/not deployed. No silent reference replacement after compaction.
- Report docs/research/simulation/2026-11-01-fno-stall-refinement/README.md; canonical root results.json, VERIFICATION.md commands/limits. Source/strict acceptance/reference freezef11544c preceded all27 annual scores. DELAY45 yields56,192/50,538/62,195; STRUCT30 yields57,243/50,726/61,496 with falls2.16/5.00/2.77% versus original2.16/5.22/4.02%. No source/threshold/grid tuning after outcomes.
- STRUCT30 keeps all169 original economic admissions and non-EFF exit lifecycles EXACT; only6 EFF losing exits1/1/4 change, all smaller losses, paired uplift1051/636/7344. No size or other-member P&L effect versus original BASE. Both adverse2024 old early-cut cases retain original exit economics, level independently verified intact at their old review. This is loss management, NOT knowledge that an entry will win or grounds for increasing its lots.
- Neither candidate beats BOTH saved references under the latest user's frozen more-profit/no-extra-annual-drawdown objective. STALL30 still has higher2025/26 profit and lower worst fall4.65%; new worst falls4.92/5.00%. Primary paired t−1.03/adjusted p0.7374 versus STALL30 fails; diagnostic t2.01/2.05 versus BASE is not substituted after scoring. All years already seen, no qualification/predictive orchestration claim.
- Verification:124 unique focused tests (25 new+45 parent+5 soft-clock+49 affected),27 fresh annual cash-path books116/126/106s,15 exact prior controls,1,464 financial/immutable/trace identities,2,928 archive prices,184 retest paths,138 first-exit lifecycles/6,868 observations/293 structural reviews. Independent27 cash paths/9 weekly vectors/two primary resampling tests and both-reference full-precision objectives verify; zero errors. Prior699 input checks reused by exact inherited hashes, not claimed fresh. Atlas291/no diff.
- Planned static exit-refinement slice finished. Remaining priorities: prospective quote/depth/slippage/cost evidence; separately frozen past-only variant selection with MAIN explicit, closed labels and calibration/sample guards. Only6 changed losses are not winning-entry confidence.2023 option exam stays deferred/unscored until requested. Stop fitting more knobs to these same years and calling it independent proof.
- Larger-size idea is CONDITIONAL LATER research only, since plan/evidence gaps remain: bounded strategy-specific allocation within unchanged own-cash/per-trade/daily/portfolio budgets, same-cap/equal-risk controls, concentration/gap/full-premium/spread/ruin stress and fresh calibrated evidence. No unlimited lots, risk-budget widening or promised unchanged future drawdown. All existing normal2/3 caps and LOW TPB1lot unchanged; no real-money authority inferred.
- Dev research/docs pushed only, no application/env/config/migration/Production/capital/lot/order/message/restart/deployment change. Production sampled HTTP200 and checkoutc97cb8c unchanged; unrelated dirty slices retained. Workers finished, rollback stops research workers only. Result identity follows; post-run helper packet at fixed handoff SHA is consistency packaging, not preregistration/profit proof.


## November 1 — N05 early-exit refinement frozen; sizing deferred

- Resume by reading docs/FNO_RESEARCH_REFERENCE.md/json AND docs/FNO_RESEARCH_CHALLENGERS.md/json. BALANCED_RETEST_N03 and BALANCED_RETEST_STALL_N04 remain unchanged/unqualified. Research orchestration design defect fixed, profitable strategy-variant selection NOT proven. Owner permits later selective sizing only after current plan; no assumption that a signal knows it will win.
- New contract docs/research/simulation/2026-11-01-fno-stall-refinement/PLAN.md freezes TWO balanced-entry exit refinements: DELAY45 current stagnation review from45min versus STRUCT30 existing30min eligibility plus fresh closed-bar loss of immutable original retest level. No indicator grid, wider stop,90min branch, averaging or size/risk/capital increase. Native soft60/progress/trail/stops/hard-flat remain active when candidate conditions absent.
- Pre-score availability audit covers all12 prior normal balanced early-review locations (3/4/5), all have immutable level/fresh closed context/positive bid. No outcome-based gate fitted.25 new focused tests pass (1.48s):45 boundary/current eligibility, strict LONG/SHORT level crossing, unavailable/stale/nonfinite data, exact level provenance, separate per-leg clocks/restoration, BASE delegation and native urgent exit priority.
- Source/config/data/daily/memo/BOTH retained-reference hashes/availability/acceptance freeze precedes27 fresh annual replays (9/year): normal+ONE balanced BASE/STALL30/DELAY45/STRUCT30 plus normalMAIN BASE. Fifteen controls must match N04 economics; unchanged fee/quotes/stress and all brakes. Current normal2/3-lot and added-LOW TPB1lot caps unchanged. Old699 source/input checks reused only by hashes.2023 options/exam deferred/unscored.
- Latest user risk objective registered BEFORE scores: both new normal candidates must net>=BOTH references each year and annual closed drawdown<=BOTH each year (no extra1.5x allowance), sample/best-day/winner/halves and paired weekly/max-t evidence versus STALL30. Full-precision net/drawdown checks. All years seen, even a pass exploratory only; unchanged future drawdown is not guaranteed.
- Remaining:27 runs, parent/affected regression, independent first-exit/structure/price/immutable-admission/cash/statistical checks, per-day reports and next contract. Larger-size work is conditional later research within unchanged cash/per-trade/daily/portfolio budgets and stressed gaps/spreads/concentration, never unlimited lots or automatic live permission. Read SOURCES.md risk disclosures; no production/money authority from a forecast.
- Dev research/docs only, no app/config/migration/Production/order/message/money/restart/deployment change. Preserve unrelated work; max3 memory-guarded workers,550s resumable slices. Atlas291/no diff. Rollback stops research workers, retains all failed/unchanged reference evidence. Prospective evidence and a separate past-only selector study remain gates.


## November 1 — N04 final result identity; durable references must survive handoff

- FIRST READ docs/FNO_RESEARCH_REFERENCE.md/json AND docs/FNO_RESEARCH_CHALLENGERS.md/json. Preferred BALANCED_RETEST_N03 (56,192/50,090/54,153) unchanged; separate BALANCED_RETEST_STALL_N04 (51,303/54,051/77,135) is the stronger seen-data challenger, still unqualified. Exact configs/source/result/eval hashes retained; never silently overwrite either reference after compaction.
- Results/report **25ff047**, pushed; pre-score source/reference freezea70e4e7. Read docs/research/simulation/2026-11-01-fno-exit-ablation/README.md, root results.json and VERIFICATION.md.99 focused tests,54 fresh annual books,15 exact controls,2,622 economic/trace identities,5,244 prices,138 retest paths,591 first-exit lifecycles/29,649 observations and eight independently adjusted comparisons verify. Prior699 input checks reused by exact hashes, not claimed fresh. No normal candidate qualifies;2024 sacrifice and t1.50/p0.1821 remain.
- Native60/90 clocks are soft stagnation checks, NOT maximum holds. Effective minimum progress0.5R already preserves the>=1R continuation cases:18 BASE/CONTINUE annual comparisons and877 closes identical. Original N03 combined and N04 STALL original-entry economics match12 annual controls.54 continuation selections add no profit. Correct earlier wording; preserve native winner management, drop redundant90 hypothesis.
- Next separately freeze two early-review refinements on balanced entry only:45min stagnation versus30min plus fresh closed-bar loss of original retest level, first audit causal early-review fields. Retain both reference books, MAIN and equal-size attribution; no outcome-labelled recovery rule, parameter grid, hindsight-year mixture or newly claimed predictive orchestration.2023 options/exam deferred/unscored, prospective evidence before deployment/money/partner qualification.
- Dev research/docs only, no application/config/migration/Production/money/order/message/restart/deployment change. Production sampled HTTP200/checkoutc97cb8c unchanged. Other authors' dirt retained; workers finished. Post-run helper packet follows at this fixed handoff SHA; consistency packaging is not preregistration/profit proof. No Production rollback required.


## November 1 — N04 complete; preserve preferred reference AND separate challenger

- READ docs/FNO_RESEARCH_REFERENCE.md/json and docs/FNO_RESEARCH_CHALLENGERS.md/json on resumption. Preferred **BALANCED_RETEST_N03** remains exact and unchanged:56,192/50,090/54,153. New **BALANCED_RETEST_STALL_N04** is separately recorded:51,303/54,051/77,135, closed falls2.16/4.65/2.76% versus2.16/5.22/4.02%. Better seen-data total/minimum-year/worst drawdown, but loses4,888 in2024 and fails paired t1.50/adjusted p0.1821. Neither is qualified/deployed; no silent substitution after compaction.
- Canonical report docs/research/simulation/2026-11-01-fno-exit-ablation/README.md, root results.json and VERIFICATION.md. Source/reference/acceptance a70e4e7 committed before54 new scores, no new thresholds/grid or post-result strategy tuning. STALL_ONLY and CONTINUE_ONLY are exact branch ablations; all eight normal comparisons fail unchanged acceptance. Old N02 choices fixed, no newly trained profitable orchestration claim.
- IMPORTANT description correction:60/90min are SOFT stagnation checks, not maximum holds. Native exit closes only untrailed trades below effective0.5R progress; continuation requires>=1R and is already exempt. CONTINUE_ONLY exactly matches BASE in18 annual pairs/877 closed lifecycles;54 threshold selections add no economic benefit. Twelve old combined-HORIZON comparisons match new STALL economics exactly. Native five-boundary tests/source/effective parameters prove it; remove redundant90 hypothesis from next round, not native winner management.
- Exact-entry STALL balanced pairs:2024 three trades (one helps/two recover after early sale), delta−4,888;2025 three help+2,426;2026 five help+10,117. Total2026 uplift22,983 also includes other-member cash/sizing12,866. Resized/unmatched admissions stay unpaired. Source-bar audit63 original EFF cases keeps causal features separate from later labels/lineage; no fitted case gate or hindsight-year switching.
- Verification:99 unique focused tests (45 new/parent+49 affected+5 native soft-clock),54 annual books184/194/162s,15 exact prior controls,2,622 financial/immutable-admission/accepted-trace identities,5,244 archive prices,138 retest confirmations,591 first-exit lifecycles/29,649 observations. Independent54 cash paths/18 weekly vectors/eight resampled comparisons verify; zero errors/rounded-flag changes. Prior699 raw/cache/coverage checks REUSED by identical source/input hashes, not claimed fresh. Atlas291/no diff.
- Next N05 contract: audit early-review causal fields, then separately freeze TWO refinements on balanced entry only:45min stagnation review versus30min requiring fresh closed-bar loss of original retest level; retain native soft checks/stops/trail/hard-flat when condition absent. Compare both retained references, MAIN and equal-size controls; no sweep or outcome-labelled recovery filter. A future variant selector needs a separate past-only study, MAIN explicit.2023 option exam remains deferred/unscored; prospective evidence before promotion.
- Dev research/docs pushed only; no application/config/migration/Production/money/order/message/restart/deployment change. Sampled Production HTTP200 and checkoutc97cb8c unchanged. Other authors' dirty slices preserved. Workers finished, rollback stops research workers only. Final result identity follows; post-run helper packet at that handoff SHA checks consistency, not preregistration/profitability.


## November 1 — persistent balanced reference and N04 exit ablations frozen

- READ docs/FNO_RESEARCH_REFERENCE.md/json first when resuming: preferred **BALANCED_RETEST_N03**, exact N03 NORMAL|TPB_ONE|RETEST, source2de5448/results4a90fdc/handoffcee2204. Net56,192/50,090/54,153; drawdown2.16/5.22/4.02%; complete book and freeze/result/evaluation hashes retained. Preferred balanced seen-data reference, NOT a universal best, qualified or deployed strategy. No silent replacement after compaction or a higher-total trial.
- Owner authorizes next plan with cautious parameters. N04 docs/research/simulation/2026-11-01-fno-exit-ablation/PLAN.md freezes TWO exact ablations of N03 HORIZON: STALL_ONLY30 versus CONTINUE_ONLY90. No new thresholds/grid or combined third candidate. Native stops/trail/hard-flat/entry limits/cash/brakes stay active; per-leg policies restore on errors. Underlying retest entry is unchanged in BALANCED_RETEST context.
-54 planned fresh annual full-cash books: MAIN/TPB_ONE/BALANCED_RETEST/CORE_SELECT normal each BASE/STALL/CONTINUE; fixed-one-lot MAIN/BALANCED diagnostics. Fifteen BASE controls must reproduce N03 exactly; TPB_FULL/combined HORIZON comparisons reused by sealed hashes and not recounted. Old N02 daily choices unchanged, no retraining. Fresh250k/year, same fees/modelquotes/stress; all three years already seen,2023 exam deferred/unscored.
-15 new focused tests pass (1.40s): parent condition cases, forbidden opposite branch, unknown modes, concurrent legs/restoration, unchanged BASE delegation/retest entries, native urgent exit priority, reference hash/status integrity. Source/config/data/daily/memos/decision/reference hashes and all18 books/unchanged eight-arm acceptance frozen BEFORE scores. Atlas regenerated291/no diff. No strategy parameter chosen from results.
- Remaining: run54 books, affected/parent regression checks, exact archive setup/first-exit audits, full statistics/entry-effect/causal-case reports, preserve failures and record result identity. Describe source-bar failure features without using outcomes/year as inputs; no new fitted selector this round. No live/profit/partner qualification inferred.
- Dev research/docs only; no application/config/migration/Production/money/order/message/restart/deployment change. Preserve unrelated work, at most3 memory-guarded workers in550s slices. Rollback stops research workers; keep existing balanced reference and all evidence. Source/model/score changes require separate explicit later freeze, prospective evidence still needed.


## November 1 — N03 final identity and next exit-ablation contract

- Results/report **4a90fdc**, pushed; source2de5448 preceded57 new annual replays, reporting-only31d1dd9 fixed the preserved TPB_FULL size assertion before outcome review. Canonical report docs/research/simulation/2026-11-01-fno-eff-improvement/README.md, root results.json, commands/limits in VERIFICATION.md.79 focused tests;12 exact controls;2,001 trade/trace/economic identities,4,002 prices,144 retest confirmations,381 first-exit lifecycles/15,001 observations;699 raw/cache sessions and independent57 paths/eight adjusted tests verify. No candidate qualifies.
- RETEST main earns more in2024/2025 and less2026 (+37,258/+14,899/+25,066), lower drawdown each year. TPB_ONE+RETEST +56,192/+50,090/+54,153 is a balanced seen-data lead, not a promotion. HORIZON helps2026 but hurts earlier years. Standalone EFF remains inconsistent; one-lot MAIN diagnostic gains do not establish pure EFF alpha or authorize a new live size cap. No hindsight best-year combination.
- Next separately freeze TWO exit arms, stall-only30 and continuation-only90, under unchanged MAIN/N02/TPB benchmarks and exact-entry/fixed-size/whole-cash attribution. Keep RETEST as entry research lead; analyze lost2026 setups using causal source features before any separate adaptive variant selector. Do not tune these scores, change the frozen2023 exam or activate a failed candidate.2023 remains deferred/unscored at owner request; prospective evidence required.
- Dev research/docs only, no application/config/migration/Production/money/order/partner-message/deployment change. Production checkoutc97cb8c and sampled HTTP200 unchanged; other authors' dirty work retained. All replay/verifier workers finished. Post-run helper packet follows at this final handoff SHA; consistency checks are not preregistration or profitability proof. No Production rollback action.


## November 1 — N03 complete: EFF retest helps balance, neither variant qualifies

- Report docs/research/simulation/2026-11-01-fno-eff-improvement/README.md; canonical root results.json, corrected reporting/reconcile.py, full VERIFICATION.md. Source2de5448 froze two independent EFF hypotheses before57 scores; reporting-only31d1dd9 corrected TPB_FULL normal-size assertion before outcome review, original frozen assertion retained. No policy/cost/acceptance/source tuning after scores.
- Main BASE +16,371/+5,710/+30,540; RETEST +37,258/+14,899/+25,066 with lower closed drawdown EACH year2.16/4.79/3.77% versus3.87/7.47/4.80%. HORIZON +5,890/+279/+47,191 helps2026 but harms earlier years. RETEST improves2024/2025 and aggregate but sacrifices5,474 in2026. All are fresh250k/year NIFTY single-leg models after declared fees/quotes/stress, not a whole-system total or small live-account forecast.
- Strong TPB_ONE+RETEST lead +56,192/+50,090/+54,153, drawdown2.16/5.22/4.02%; baseline+28,540/+36,173/+71,443. More balanced, but gives up17,290 in2026 and fails paired evidence. No standalone EFF variant is profitable all three years. Matched ONE MAIN RETEST improves all-year totals (+22,242/+17,017/+25,566 versus+5,974/+14,810/+24,671) but is diagnostic, not a selected new cap or pure EFF alpha; its2026 EFF contribution itself drops. All eight normal candidates fail frozen acceptance; no promotion.
- Verification:79 unique focused tests (30 new+49 affected),57 new full-cash annual replays (194/210/176s),12 exact N02 normal controls,2,001 financial/immutable-admission/trace identities and4,002 archive prices. Independently reconstruct144 retest confirmations and381 HORIZON lifecycles to first executable exit across15,001 observations;38 replayed lifecycles extended. Counts overlap repeated books, not independent samples. All699 raw/cache sessions match freshly; coverage footprints/gaps retained. Independent57 cash paths/19 weekly vectors/eight adjusted tests; zero errors/rounded flag differences. Atlas291/no diff.
- Caveat retained: the already-running wrapper's final old analysis call exited1 on the known incorrect TPB_FULL assertion; corrected reporter then verified unchanged57 engine scores. No engine replay failed or result was hidden. All years seen, candle-model/normalized-lot/fees/gap/regime limits remain; tests are not profit proof.
- Next separately frozen two-arm EXIT study: stall-only30 versus continuation-only90, preserve exact-entry economics and complete cash-path/cost/risk checks; no retrospective combination by year. Retain RETEST as an entry research lead; audit missing2026 setups using only knowable entry features before any separately registered adaptive variant selector. Keep MAIN/N02/static TPB_ONE/TPB_FULL and fixed-size attribution controls.2023 exam/options remain deferred/unscored; prospective evidence required for promotion.
- Dev research only, pushed. No application/config/migration/money/order/partner-message/Production edit/restart/deployment. Production sampled HTTP200, checkoutc97cb8c unchanged. Other authors' dirty work preserved. Research workers finished; rollback stops research workers, no Production action. Final result identity follows; post-run evidence packet at that handoff SHA is consistency packaging, not preregistration or profitability proof.


## November 1 — N03 reporting-only size assertion corrected before outcome review

- During static verification, the frozen analyze_eff.py was found to incorrectly assert every LOW-day TPB trade has65 shares. The PLAN explicitly allows TPB_FULL normal sizing and caps only TPB_ONE LOW trades. Separate reporting/reconcile.py preserves the frozen analysis and changes only that assertion: all LOW trades must be puts; only selected TPB_ONE must be one lot. No strategy/parameter/book/input/acceptance/freeze change and no new outcomes reviewed before this correction.
- Source2de5448 remains byte-identical and all57 declared replays continue under its guard. Canonical final reconciliation uses the separate corrected reporter; the original assertion is retained for audit. This does not relax any strategy/risk rule or remove a failed result.30 new tests pass; affected regressions/replays and independent archive checks remain in progress. Dev only,2023 and Production untouched.


## November 1 — N03 EFF strategy improvement frozen before scores

- Owner authorizes underlying strategy work after N02. Selector design defect is fixed in research, not proven qualified. New contract docs/research/simulation/2026-11-01-fno-eff-improvement/PLAN.md targets EFF2025 losses with two separate hypotheses: RETEST waits up to three closed bars for breakout-level retest/resumption; HORIZON trims stagnant net-losing trades from30min and conditionally extends net-positive continued moves60→90min. Original stops/trail/entry and hard-flat deadlines/cash/brakes remain active; no combined third arm or threshold grid.
- Pre-score feature probe checks all63 existing MAIN EFF admissions (18/27/18): causal fresh contexts, dated contracts and positive modeled bid/ask available at all; no invalid-volume context at those locations. These are availability locations, not counterfactual decisions or new scores. Historical IV/news/depth remain unavailable and are not invented. All three years seen;2023 unchanged/deferred/unscored.
-30 new focused tests pass, including future-bar mutation, retest direction/window/day/gap/stop/crisis invalidation, repeated-bar consistency,30/60/90/bid/net-cost boundaries, separate concurrent-leg clocks, policy restoration on error and actual hard-flat priority. Source/configuration/data/memos/daily/unchanged N02 selector choices/2023-exam hash frozen before scoring. Atlas291/no diff.
- Planned57 fresh annual replays: normal EFF_ONLY/MAIN/TPB_ONE/CORE_SELECT each BASE+RETEST+HORIZON, unchanged TPB_FULL reference; matched fixed-one-lot EFF_ONLY/MAIN each three variants. Fresh250k/year, inherited fees/quotes and stress(200+5*lots)*lots, all brakes intact. Keep old CORE_SELECT daily choices fixed to isolate underlying changes; no retraining. Four normal baseline contexts/year must exactly reproduce N02 economics before interpretation.
- Score eight predeclared normal context/candidate pairs under fixed best-winner/day, all-year matched improvement, sample, half-year, drawdown and paired-weekly/max-t checks. Fixed-one-lot runs expose sizing dependence, not a selectable new optimum. Record setup/exit choices by exact immutable admission, independent archive prices/rule checks, displaced entries and every failure. No fresh qualification from seen years.
- Remaining: run and verify all57 books, affected regressions, per-day/context report, identities and next contract. Dev research only; no application/config/migration/money/order/message/Production change or deployment. Preserve unrelated work; at most three memory-guarded workers in550s slices. Rollback stops research workers and retains resumable output.


## November 1 — N02 final result identity and next experiment

- Results/report commit **4aceb02**, pushed; source cb222ba and daily decisions8e2d795 preceded their respective scores. Read docs/research/simulation/2026-11-01-fno-core-selector/README.md and VERIFICATION.md; root results.json is canonical.65 focused tests,18 fresh annual books,806 exact admission/trace lifecycles,1,612 archive prices and699 fresh raw/cache sessions verified. No candidate passes the frozen best-day/paired-evidence acceptance, despite higher net and preserved2026 MAIN opportunities.
- CORE_SELECT nets +16,371/+14,501/+50,391 versus MAIN +16,371/+5,710/+30,540 (fresh250k/year, modeled costs). Only9,305 of2026 uplift is added-trade net;10,546 is changed main-origin sizing/cash. Static TPB_ONE is stronger on all three seen years (+28,540/+36,173/+71,443) and remains a named unqualified comparison, not an activated replacement.
- Next frozen study: MAIN explicit incumbent, static TPB_ONE/TPB_FULL and unchanged adaptive controls, matched fixed-one-lot attribution; audit causal option-payoff feature availability before at most two new hypotheses. Any EFF stop/exit change requires its own later freeze. No threshold relaxation, profitability claim or live promotion.2023 stays deferred/unscored until the owner later requests it; all2024–2026 data already seen.
- No application/config/migration/real-order/partner-message/money/Production changes. Production checkout c97cb8c and sampled HTTP200 unchanged, unrelated dirt retained. Replay workers completed. A post-run consistency packet is generated after this handoff at its fixed SHA; it is not preregistration or execution/profit proof. No Production rollback required.


## November 1 — N02 completed: main retained, switching improves replay but fails promotion

- Canonical report: docs/research/simulation/2026-11-01-fno-core-selector/README.md; results.json and VERIFICATION.md hold all scores/contracts/commands. Source cb222ba and699 daily-choice hashes8e2d795 were pushed BEFORE their respective scores. No decision-source/configuration/acceptance tuning after results.
- Current MAIN after costs:2024/2025/2026-to-Oct28 +16,371/+5,710/+30,540. New CORE_ADD +16,371/+8,712/+50,391; CORE_SELECT +16,371/+14,501/+50,391. Both retain all33 MAIN2026 signal/entry opportunities; seven quantities change, so26/33 match complete economics. CORE_SELECT intentionally omits three2025 EFF entries (two losses, one tiny winner).2026 improvement19,851 comprises9,305 from four LOW additions and10,546 changed main-origin sizing/cash path; do not call all of it selection alpha.
- Diagnosis: MAIN2025 EFF−21,174 offsets TPB+21,414;15/27 EFF time stops and gross already negative8,798. Fixed-lot EFF also loses; five EFF positions lose net despite favorable underlying exit move. MAIN2026 OR20/TPB supply most gains, EFF still contributes; blanket calls/EFF deletion discards winners. Complete MAIN was absent from N01's expert universe/objective; that design is corrected here, not a Production incident.
- Neither candidate passes unchanged acceptance:2025 depends on its best day; paired weekly t1.22/1.42 and exploratory two-arm adjusted p0.1613/0.1006 fail. CORE_SELECT2025 closed drawdown7.96% versus MAIN7.47%. Stronger static TPB_FULL +15,337/+47,892/+77,233 and new TPB_ONE +28,540/+36,173/+71,443 remain explicit unqualified controls. All years seen; no live-profit proof.
- Verification:18 new annual shared-cash replays, nine exact legacy controls,806 reconciled closes/immutable admission and trace bindings,1,612 exact archive quotes,699 freshly matched raw/cache sessions. Independent699 models/1,398 choices, zero future/unclosed labels/mismatches.16 selector/contract tests +49 existing affected tests pass (65 unique). Atlas291, no diff. No failed runs hidden; all source/price/financial/clock checks pass under declared model limits.
- Next round before2023: preserve MAIN default/priority/exits, compare static TPB_ONE/TPB_FULL and fixed-one-lot sizing control, audit causal option-payoff features, then separately freeze at most two net-payoff hypotheses and any later EFF-exit experiment. Do not loosen these tests or promote failed selectors; prospective evidence still required.2023 exam/data untouched and deferred at owner request.
- Dev research only, pushed; no application/config/migration/money/order/partner-message/Production edit/restart or deployment. Sampled read-only Production HTTP200 and checkout c97cb8c unchanged. Other authors' dirt preserved. All replay workers finished; stop research workers for rollback, no Production action. Post-run helper packet follows the final handoff identity; it checks consistency, not preregistration/profit.


## November 1 — N02 references reproduced; daily choices sealed

- Source/config/data contract **cb222ba**, pushed before scoring. All12 reference replays finished (2024/2025/2026:74/80/64s, three workers). MAIN, NO_EFF and TPB_FULL reproduce all nine earlier whole-book controls trade-for-trade/economics after member-name normalization.569 reference closes reconcile with immutable admission terms, costs, deadlines, cash/risk and bounded admission traces; zero errors.
- Independent audit reproduces699 daily models,1,398 relative scores and1,398 policy choices; maximum arithmetic difference2.28e-13, zero future/unclosed labels or mismatches. Raw/cache comparisons freshly match248+248+203=699 frozen sessions.12 new selector tests and49 existing book/replay/weak-spot tests pass. No package installation or runtime edits.
- Before candidate scoring, decision-manifest.json now seals all12 reference file hashes and all699 daily decisions for both policies.2024 both stay MAIN all248 days;2025 CORE_ADD uses MAIN209/TPB_ONE39, CORE_SELECT MAIN141/NO_EFF68/TPB_ONE39;2026 both MAIN152/TPB_ONE51. These are choices, not profitable outcomes. Six actual shared-cash candidate replays remain, then exact archive-price/trace/profile audits and unchanged acceptance tests.
- Only offline Dev research.2023 unchanged/deferred; no order, money, messaging, application/config/migration or Production edit/restart. Sampled read-only Production health HTTP200, checkout c97cb8c unchanged. Preserve other authors' work. Stop research workers for rollback.


## November 1 — N02 incumbent-aware selector frozen before testing

- Owner asks why N01 missed MAIN and to improve/test on2024–2026;2023 explicitly deferred, unchanged and unscored. New plan `docs/research/simulation/2026-11-01-fno-core-selector/PLAN.md` corrects the expert universe/objective: MAIN is a whole-policy incumbent, not individual experts stripped of its eligibility/priority. N01 learner2026 took60 LOW-day TPB trades and0 of MAIN's33 exact signal/entry opportunities.
- Diagnosis: MAIN2025 EFF −21,174 versus TPB+21,414; fixed-one-lot EFF also loses−13,653, so this is not only sizing. MAIN2026 OR20+10,639 and TPB+12,899 supply most profit; EFF contributes+3,904 and calls/puts vary by member/year. Do not ban an entire direction or delete EFF merely from one year's result. Funnel counts are evaluations, not missed trades; no unmatched economic pairing.
- Four whole-policy references: unchanged MAIN, NO_EFF, original TPB_FULL low-day extension, TPB_ONE with ONLY low-day additions capped at one lot. Two candidates: CORE_ADD defaults MAIN and may add TPB_ONE; CORE_SELECT may also choose NO_EFF. Both require prior84-session paired improvement versus MAIN, sample/best-day/drawdown guards and two consecutive daily decisions; missing evidence immediately returns MAIN. All current stops/exits/cash/brakes/deadlines stay active, no reset or forced liquidation on profile changes.
-12 focused tests pass: incumbent fallback, paired-versus-absolute objective, future/unclosed-label mutation, hysteresis, lucky-day refusal, MAIN signal priority, low puts-only rule, scoped cap restoration on error, initial economic identity and stable member management. Source/config/data/daily/memo/legacy-hash freeze precedes12 reference runs; daily model hashes committed before6 real cash-path candidate runs. Baseline eligibility preservation is not a guarantee of unchanged P&L because extra losses affect equity/brakes.
- Strongest static TPB_FULL is an explicit benchmark. No underlying parameter search or fresh qualification from these seen years. All18 new results, entry retention/displacement and bounded admission traces remain to run. No application/config/migration/Production/order/money/message changes. Atlas regenerated; preserve unrelated work, stop research workers for rollback, record source/model/result identities and commands in final handoff.


## November 1 — N01 final result identity and successor contract

- Results/report **6d1095d**, pushed. Canonical report: `docs/research/simulation/2026-11-01-fno-intraday-router/README.md`; corrected machine output `freshness/results.json`. Source/model identities and complete commands in VERIFICATION.md.166 focused tests,63 fresh replays,10,880 closed-record reconciliations,699 fresh raw/cache checks;2,840 corrected decisions/5,680 archive prices/29 state exits verified. No router passes; no application/Production/money/message change.
- Adaptive switching is demonstrated in research, including actual mixed-expert days; it fails profitability/risk/consistency across the studied years. The2025 loss is not limited to sideways paths. A state classifier is not a forecast of its next option trade's net payoff. Keep current main and the existing unchanged2023 exam; do not activate these failed routers or amend that exam.
- Next research contract: a separate small frozen N02 study predicts net opportunity conditional on causal price/expected move, actual option premium/expiry time, quote spread/age/liquidity, clock and direction/volatility. Audit sample availability before selecting models; compare current MAIN and the existing TPB-on-low-day benchmark under identical shared cash/exits/costs. At most two declared variants, no retrospective day labels or unsupported news/depth inputs, no tuning these outcomes into qualification. Prospective evidence is required for any promotion; data repairs/versioning and real cost measurement remain separate.
- Production checkout c97cb8c unchanged; read-only sampled HTTP200. All workers finished, original/corrected failures preserved, other authors' dirty work retained. Post-run helper packaging follows this documentation commit at its fixed SHA; it verifies consistency and does not preregister or prove execution/profit. No config/migration/deployment/rollback action; stop research workers if needed.


## November1 — N01 complete: intraday switching built/tested; no promotion

- Final report: `docs/research/simulation/2026-11-01-fno-intraday-router/README.md`; canonical corrected `freshness/results.json`, original results retained. Six experts, five-minute causal state/persistence, fixed switching, confirmed state-exit ablation, and monthly past-only selector were actually replayed. This implements adaptive selection in the research adapter; it is not an application/live-trading feature or a qualified replacement.
- Normal shared-cash annual results (freshRs250k, fees/modeled spreads/extra costs;2026 throughOct28): current main +16,371/+5,710/+30,540; static mix +12,875/−38,385/−38,456; fixed switch +36,408/−37,734/−38,812; switch+exits +38,286/−38,560/−37,877; learner −6,034/−37,957/+5,090. None clears frozen stability/risk/main-improvement/statistical bar. No change to main or Production and no real-money authority inferred.
- Attribution corrects the motivating assumption: the old2025 standalone breakout lost −81,659 on archived two-way paths AND −31,834 on archived directional paths. Its causal RANGE-at-entry category flips +78,396/−23,604 between2024/25. Even main2024 profits are on eventual two-way paths under this proxy. Full-path labels are descriptive hindsight, never router input. DTE/clock post-run partitions also do not isolate an all-year-profitable group; not strategy tests.
- Real switching proof: fixed route has25/3/5 days with multiple admitted experts; learner18/10/0. In2026 learner chooses onlyTPB (60 trades), making+5,090 below main. Record usage, overlapping normal-paper positions, early90-session fallback and losing examples honestly. No independent-arm profit sum or compounded/15k-account claim.
-63 fresh replays (45 original+18 freshness reruns;27 base copies NOT counted again),10,880 closed-record reconciliations; zero unresolved/financial/cash/clock/memo defects, max net error<Rs0.00005. All166 focused tests pass,699 fresh raw/cache sessions identical. Independent decision audit checks2,840 state/expert/model/fallback decisions,5,680 actual archived entry/exit prices and29 state exits.34 models/97 positive cell scores verified past-only;3,669 counterfactual labels are not independent trades.
- Correctness repair: stale closed-bar END age>=5min disables state admissions/exits; normal position management still runs. Source/model freezes preserved; training inputs/models and ALL18 rerun economics unchanged, so this repairs a latent boundary and does not manufacture improvement. One report-path retry copied missing existing attribution artifacts by hash, with no replay/source/model change. Original boolean scalars serialize natively.
- Source **2b1e2b0**, original models **67e384e**, freshness source **c3cd451**, corrected models **65f344e**, all pushed before their respective scores. Full commands/limits in VERIFICATION.md. Final result identity follows in the handoff. Atlas291/no diff; Production checkoutc97cb8c and sampled HTTP200 unchanged. No config/migration/deployment/Production/order/message changes; unrelated dirty work preserved. Rollback: stop research workers, retain evidence.
- Next plan: retain main and the unchanged six-book2023 exam/rule; measure prospective quote/depth/fill costs and version data repairs. A next SMALL frozen adaptive study must predict trade-level net payoff using causal option premium/expected move, time-to-expiry, spread/liquidity/age, clock and direction/volatility, not just a day label. Compare with current MAIN and the existing TPB-low-day benchmark; audit chronological scores and actual shared cash/exits. At most two predeclared variants, no threshold sweep on these seen years; independent fresh paper evidence before promotion. Historical news/breadth/order flow needs genuine arrival/constituent/signed-trade inputs. No profitability or loss-prevention guarantee.


## November1 — N01-F models sealed; original outcomes retained before corrected replay

- All45 parent replays complete with zero financial/memo/clock issues;8,040 closed records reconcile. No parent adaptive policy passes. Parent results remain in `fno-intraday-router/results.json`; no rule changes are being chosen from those returns.
- Corrected freshness source **c3cd451** was frozen before correction scoring. All34 models rebuilt and independently audited. None of the3,669 STATIC training entries used a stale bar, so derived labels AND model files are byte-identical to the original version. Label/cash/quantity/price changes=0;97 positive expert-cell scores independently verified. Record this fact rather than claiming an improved model.
- Commit corrected model manifest before18 new candidate replays, preserving all27 base books by exact hashes. Those reruns check whether the freshness guard changes any actual admission or state exit; new book identities/caches keep both versions. Total fresh research replay count will be63, not90.166 focused tests pass (161 original regression plus5 freshness boundaries); all699 raw/cache packets agree. No application/config/migration/Production/order/2023-exam change. Final corrected results and decision/price audit remain.


## November1 — N01-F stale-state input repair frozen independently

- Gap audit before reviewing adaptive P&L found the parent latest-closed-bar lookup can retain a pre-gap state until a post-gap bar closes. Nested `fno-intraday-router/freshness/PLAN.md` corrects only this contract: closed-bar END age>=5min means UNAVAILABLE, with empty switch-exit history. Ordinary stop/trail/hard-flat still run first. No strategy, score, cost or acceptance threshold tuning.
- Five focused tests pass (4:59/5:00 age boundary, long-break resumption, no-bar/fresh cases, no fabricated switch exit). Parent source/model freezes and45 original replay outcomes remain intact. New source freeze precedes correction scores; rebuild34 monthly models from unchanged STATIC economics, relabel only stale-state inputs, commit hashes before18 corrected candidate replays.
- Reuse27 base books by exact hashes and input-independence proof: STATIC routing does not use state to choose/manage its trades, while their model-label view is independently corrected. Do not count those27 as fresh scores again. Final reports compare both versions and use corrected candidate evidence. Same risk/deadlines/cash, all699 sealed sessions, unchanged2023 exam; no application/config/migration/Production/order change. Atlas regenerated, owner work preserved.


## November1 — N01 base parity and past-only models sealed before adaptive scoring

- Source freeze **2b1e2b0**, pushed before27 base replays. All three years reproduce current main and old low-ADX Donchian trade for trade.27 books/5,200 closed records reconcile to <Rs0.00005 with zero unresolved/financial/clock/memo defects.161 focused tests pass; all699 cached sessions freshly reparsed from sealed raw and identical. No data API calls or Production changes.
- `training-manifest.json` seals34 monthly models and the exact27 base files.3,669 independent counterfactual-expert labels; an independent statistics audit checks97 positive expert-cell choices, sample windows/counts/ranking, max score discrepancy<1.2e-13 and zero future/unclosed labels. Commit this manifest before18 actual router replays; no parameter changes after attribution.
- Diagnostic correction to the motivating story:2025 breakout losses include −81,659 on archived two-way days AND −31,834 on archived directional days. Full-path labels are hindsight-only and never enter a model. The same causal RANGE-at-entry bucket earns +78,396 in2024 but loses −23,604 in2025. Current-state classification alone is not a profit forecast; actual adaptive-book tests still decide the result.
- Three frozen variants remain RULE, RULE_EXIT and LEARN, with matched static/current controls, real shared cash and ordinary stops/deadlines. Candidate outcomes, usage, as-of/fallback and risk/statistical acceptance remain pending. No strategy/main/runtime/config/migration/order authority/2023 exam change. Atlas regenerated; stop research workers for rollback and retain all unrelated work.


## November1 — N01 intraday strategy switching frozen before replay (Dev research)

- Owner requests strategy changes as the day evolves, rather than applying one breakout to every weak-day opportunity. Prior +52,663/−113,494 figures were standalone one-lot research under dailyADX<30, not Production losses. New study `docs/research/simulation/2026-11-01-fno-intraday-router/PLAN.md` updates causal state at each closed5min bar; explicitly compares current main, same-expert static mix and dynamic routing.
- Six experts: four shipped entry/exits, Donchian g2 and Bollinger g2. New experiments permit repeated qualifying triggers after an earlier unsuitable signal; separate old-breakout control preserves first-trigger semantics and exact old parity. Named stretch0.5 and original cash/risk/crisis/expiry/deadline gates retained.
- Three frozen variants: fixed trend/range/transition switching; same entries with priced regime-invalidation exits after15min/three confirmed bars; monthly past-only expert learning with252-session window, shrinkage/sample guards and declared90-session fixed-rule fallback. No final-day labels, full-sample smoothed states or future trade outcomes. Two-label persistence and immediate missing/shock resets; existing positions always managed.
- Source/config/data/daily/memo/settings freeze before27 base replays; commit monthly-model hashes before18 candidate replays. Total45 new replays planned. Exact normal cash and one-lot diagnostics both reported; all years already seen, fixed2023 exam untouched. User's broad mix/genome request authorizes these three controlled variants; no outcome-driven retuning.
-23 focused tests pass: every-prefix/mutation states, real warmed feature pipeline, bad/gap/shock resets, hysteresis, as-of labels, repeated triggers/old-first parity, exact leg-bound metadata, normal-management precedence, missing-price/minimum-hold behavior and native JSON scalars. All45 replay outcomes/usage/half-year/best-day/statistical/cash comparisons still to run; no profitability claim.
- No application/config/migration/order authority/Production edits or restarts. Offline guarded workers only. Atlas regeneration with this source handoff; preserve unrelated dirty files/slices. Rollback: stop research worker, retain results. Source/training/result identities and commands will be recorded in the final handoff.


## October 31 — O31i final commit identity and next-work contract

- Completed results/report commit **0f139ba**, pushed; committed selection **60c27eb** preceded all18 child replays. Full findings and commands are in `docs/research/simulation/2026-10-31-fno-broad-search/README.md` and `VERIFICATION.md`.254 fresh replays,138 focused tests,699 fresh raw/cache comparisons; no new addition passes, no application/config/migration/deployment or Production change.
- Canonical machine outputs are the strict-boolean v2 files; original frozen-source outputs remain as evidence. All51 repaired check fields preserve exact metrics and rejection verdicts. Annual fresh250k/one-lot diagnostics and matched structures are not a15k-account or live-fill proof; all three years are in-sample.
- Next acceptance contracts: (1) acquire/validate/seal the2023 option-year inputs under the existing guide, then score ONLY the unchanged six-book exam/rule once, retaining missing/unresolved outcomes; (2) predeclare a prospective cost sample/quantiles before collecting timestamped bid/ask/depth/age and any already-authorized real fills, separating modeled costs from executions; (3) version any negative-volume/calendar repair, retain original data and compare all affected sessions; (4) freeze a small new hypothesis only when its news-arrival/constituent/volatility data actually exist. No broad retuning of these seen years or new failed proposals in the2023 exam.
- Prospective paper additions still need their frozen sample/stability/cash/exits bar; a funded spread additionally needs strict multi-leg admission, own-cash/margin, hedge/partial-fill/recovery and shared-ledger proof. No approval for money or deployment is inferred. Preserve all unrelated owner work. Final post-run helper packet is generated next at this handoff SHA; it packages consistency and cannot turn seen-data research into qualification.


## October 31 — O31i complete: broad entry/exit/payoff search, no qualified addition (Dev research)

- Final report: `docs/research/simulation/2026-10-31-fno-broad-search/README.md`; full48-trial ledger and canonical strict-boolean `calendar/screen-results-v2.json` / `selected-results-v2.json`.48 fixed genomes over12 entry families, eight random controls, three main/TPB controls,15 option structures at two costs;254 fresh replays. No main-book/application/Production change or real-money activation.
- No two-sided genome earns in every year. The list committed60c27eb produced three actual direction/shared-cash replays: gap calls standalone +7,378/+293/−1,454; crossover puts +3,430/+695/−9,131; clock puts −936/+6,568/−19,910. All fail frozen stability/main-improvement/drawdown/statistical checks. Main control +16,371/+5,710/+30,540, freshRs250k each year. No compounded-account or15k-account claim; all years already seen, no new holdout.
- Fifteen bounded expressions also fail coverage/risk/cost/improvement checks. All222 parent economics sealed;2,664 rows independently rebound/repriced plus3,996 bound extension rows; zero mismatches. Matched-clock diagnostics are not joint-leg lifecycle, margin or portfolio proof; no naked/borrowed exposure or live authority added.
- Verification:138 focused tests;39,070 closed records reconciled to <Rs0.00005, zero corrected unresolved/clock/financial/memo errors. Original15 unresolved special-session rows preserved separately; all59 corrected2024 arms resolve,118 original2025/26 outputs reused by inactive-date proof/exact hashes. All699 cached sessions freshly reconstructed from raw and identical. Atlas291/no diff; Production sampled health200 and checkout c97cb8c unchanged.
- Final review repaired a research-report schema defect: NumPy statistical check booleans became text via default=str. Original source/results preserved; v2 strictly normalizes51 known flags, independently checks numeric contracts and leaves every economic value/rejection unchanged. Eleven reproducer/rejection tests pass. This is a reporting correction, not strategy tuning or a runtime feature fix.
- Learning: main calls and EFF have weak average edge before the extra execution allowance; EFF still loses2024/25 without it. Macro trend agreement is not a consistent repair. TPB remains a stronger previously studied control; no new addition is justified by these repeats. Actual side-restricted replay materially differs from trade-list subsetting; shared losses can block later main trades.
- Remaining plan, in order: original six-book2023 exam unchanged after verified acquisition; prospective execution/quote/depth cost evidence; versioned negative-volume/calendar input repair; only then a small new frozen question using genuinely available news/constituent/volatility inputs. A future funded spread needs real joint-leg cash/margin/partial-fill/recovery/exit replay before consideration. Do not append these failed proposals to the2023 exam or deploy them.
- Source freeze71fa7df; nested expression36218eb; corrected calendar2cf17d9/a832f56; parent economics0d617df; committed selection60c27eb. Final result commit recorded in the following handoff. No configuration/migration/deployment impact. Rollback: stop research workers, retain all evidence and unrelated owner work. Post-run helper packaging follows the final handoff commit and is not preregistration.


## October 31 — O31i screen reconciled; direction proposals frozen before child replays (Dev research)

- Canonical screen is `fno-broad-search/calendar/screen-results.json` with separate corrected selection. All59 corrected2024 books resolve;2025/26 reuse118 original files with exact hashes/inactive-calendar proof. Original177-replay screen retained, including15 unresolved special-session arms; never ranked as valid. Controls match prior trade for trade and ordinary RAW records are unchanged by the repair.
- No two-sided genome is positive in every year or passes the frozen bar. Unchanged2024+2025 selector proposes exactly GAP_REPAIR g0 LONG, EMA_CROSS g1 SHORT, CLOCK_MOMO g3 SHORT; commit their list BEFORE18 actual direction/shared-cash replays. No iterative retuning, qualification,2023 exam change or Production action.
- Reconciliation so far:236 fresh replays,37,740 closed records plus15 original unresolved; max net difference<Rs0.00005, no clock/financial/memo errors in corrected evidence. All699 cached sessions freshly reconstructed from sealed raw candles and identical.127 focused tests pass.
- Fifteen bounded option structures at two cost levels:222 immutable parent records,2,664 original rows independently rebound/repriced,3,996 same-direction credit/neutral rows; zero economics mismatches. No structure clears declared coverage/risk/cost/improvement bar; raw evidence remains ignored. These are matched expressions, not lifecycle/portfolio/margin proof.
- Failure partitions are descriptive only: main56 calls −7,662 after extraRs200, +3,538 before it; EFF71 trades −13,956/+244; main TPB20 +31,070 after it. Daily trend agreement is not an all-year remedy. New public diagnostic/verifier code performs no parameter selection. Application/config/migrations/order authority unchanged; Production health200. Final child results/report remain.


## October 31 — O31i-E immutable parent economics sealed before expression pricing

- All six reproduced raw MAIN/TPB controls match the prior independently verified study trade for trade: 222 closed records, zero unresolved. `expressions/parent-evidence.json` seals each source file and every complete trade record, including clocks/quantity/prices/stored risk fields. Commit before any spread/neutral expression is priced; mismatches refuse scoring.
- Focused regression complete:127 passed (78 research/new-calendar checks plus49 current book/replay/weak-spot checks). Original screen2024/25 complete;2026 and corrected calendar run still in progress. No ranking/acceptance threshold changes or2023 exam contamination. Production health200; no application/Production edits or deployment.


## October 31 — O31i-C freeze receipt consistency

- Corrected harness source/tests are2cf17d9; commit the matching regenerated freeze receipt before scoring. The launch guard correctly refused an unstaged receipt, so zero corrected replays ran. Source/hash/committed-receipt checks remain mandatory; no research rule or application behavior change.


## October 31 — O31i-C harness construction correction (Dev research)

- The first corrected-clock launch stopped BEFORE any replay: its cache tag assumed a book name field that this adapter does not have. No prices/results scored. Replaced it with an explicit calendar-contract cache tag, preserving every strategy field. Original freeze/failed launch retained in history/private receipts.
- Ten focused checks now include construction of all59 books and distinct cache keys. Re-freeze changed harness/tests before replay; no calendar/strategy/selection rule changes. Production and application remain untouched. This supersedes the initial582ab63 harness; result reconciliation remains.


## October 31 — O31i-C: special-session calendar repair frozen before corrected scoring (Dev research)

- Original broad2024 screen has15 unresolved arms on March2/May18 special split sessions. Preserved as unavailable for ranking; financial rankings not inspected to choose this repair. Official NSE notices set final close12:30. Separate nested `calendar/PLAN.md` fixes entry cutoff12:00/hard flat12:25 on ONLY those dates; no invented break/exit quotes, ordinary dates unchanged.
- Nine focused tests pass: exact dates/cutoff boundaries, normal-call parity, nested/exception restoration and stricter existing clocks. Rerun ALL59 2024 books; reuse2025/26 screens only with inactive-date proof and file hashes. Parent rules/genes/sources unchanged; separate caches/results/selection preserve original failures. Commit corrected selection before child/shared-cash runs.
- No application/config/migration/Production/order change or2023 exam change. Atlas regeneration and result reconciliation follow; all original in-sample/statistical limitations remain. Rollback: stop research worker, keep both versions and unrelated work.


## October 31 — O31i-E: same-forecast credit and neutral option expressions frozen (Dev research)

- Independent nested research slice in `docs/research/simulation/2026-10-31-fno-broad-search/expressions/`, outside the parent's bound flat source set. It adds bullish-put/bearish-call credit spreads that preserve the signal forecast, and neutral ironfly/condor expressions. Parent48-genome entry rules/selection/source are unchanged; no expression prices scored yet.
- Nine fixed expressions:50/100/150-point same-direction credits; neutral offsets0/50/100 with widths50/100; Rs200/400 extra per complete structure. Exact matched clocks, positive-volume same-minute legs, adverse modeled quotes, current four/eight-order fees; no invented missing quotes. Full-width/two-width own cash reserved; entry-only risk compatibility shown. No historical broker margin, spread lifecycle or portfolio-profit claim.
- Exact binding: committed parent-evidence hashes must seal original control files and EVERY record's economics before pricing; source SHA, record index, contract, quantity, prices, clocks and stored risk fields retained. Changed economics fail even with the same key. Stored closing stops are not claimed to be immutable initial stops.
- Five focused tests pass (cash/fee aggregation, missing/incoherent credit refusal, entry-risk causality, frozen matrix, exact-key/economic mutation rejection). Source/freeze committed before pricing; parent manifest and result reconciliation remain. Even a95%-coverage, all-year-positive diagnostic lead needs a real lifecycle, margins and fresh evidence; no qualified strategy or2023 exam change.
- No application/config/migration/deployment/Production/order authority changes. Atlas regenerated as part of source handoff; raw evidence ignored. Rollback by stopping the research worker; keep all outcomes and owner's unrelated work.


## October 31 — O31i: owner-authorized broad F&O strategy/genome search frozen (Dev research)

- **Scope:** owner allows as many strategy tests as useful, including genome search. This explicitly broadens the usual two-candidate rule. `docs/research/simulation/2026-10-31-fno-broad-search/PLAN.md` fixes48 genomes over12 entry families, eight random controls, three main/TPB controls:177 screen replays over2024/25/Jan–Oct28 2026. No application or Production edits.
- **Coverage:** adaptive/trend/channel, Bollinger/CCI/RSI/regression reversal, failed auction/gap reclaim, compression, OBV proxy and same-clock momentum; four balanced horizon/stop/target/exit genomes each. New families use their own entry logic without inheriting the four-strategy stretch rule. Main retains ADX30/stretch0.5 and its sizing/exits/brakes. Screens one lot with diagnostic brakes disabled; costs, risk/cash/expiry/clock gates retained.
- **Selection fixed before results:**2024+2025 positive net and>=12 trades/year; BOTH/LONG/SHORT subsets only propose children. Rank worst fitting-year net/trade, max6 and1/family; commit list before rerunning directions and shared main+candidate on all years. Invalid/unresolved arms never rank. All years already seen; no fresh holdout or2023 exam changes.
- **Acceptance:** parity/causality/financial bounds; positive all years, sample/half-year/best-day/weekly-t and seeded four-week-block max-t sensitivity, above valid random controls; combined improvement every year with fall<=main+1point. Complete ledger retained; statistical sensitivity does not correct all earlier searches. Passing means a research lead for fresh paper, not live qualification.
- **Option expression:** separate matched50/100/150-point debit and inverse-credit vertical diagnostics on reproduced main/TPB signals, exact-minute positive-volume legs, bid/ask+four-order fees+Rs200/400 stress. Missing or incoherent legs unavailable. Full-width own cash reserved; entry-only risk compatibility reported. No spread lifecycle/admission/margin/portfolio claim or naked/borrowed exposure. Lead rule requires>=95% compatible coverage,>=12/year,positive/stress/best-day and same-cohort improvement every year; still unqualified.
- **Verification:**35 focused tests pass: every prefix/mutated tail for both horizons of all12 families, synthetic trigger coverage, routing restores main settings, seeded controls/selection/multiplicity, missing-leg and spread-cash/fee checks. Source/data/settings/memo/control freeze will be committed/pushed before scoring; atlas/result reconciliation remain.
- **Sources/limits:** primary-source review in SOURCES.md; news/order-flow/stock residual/calendar/overnight/cross-asset domains explicitly limited by unavailable data/adapters. Raw evidence ignored; owner's unrelated dirty slices preserved. No config/migration/deployment/real-money activation. Rollback: stop workers; keep all evidence.


## October 31 — O31h complete: profitable cases explained; no reliable condition or follow-up entry (Dev research)

- **Answer/report:** `docs/research/simulation/2026-10-31-fno-conditional-followup/README.md`. Original DMI34 wins/138,11 profitable active months; recovery17/44,10 months. Large follow-through paid; frequent losses outweighed it. Recovery's three best2026 trades +12,702, the other six −1,771. Hindsight explanation is not advance prediction.
- **Advance inputs:** 182 trades reconstructed/prefix-mutated. NONE of22 described single-condition buckets per family earns in every year; no positive >=8-trade condition fits either two-year training subset in any rotation. Daily trend, volatility, opening range, VWAP, volume and clock were observable but did not establish predictive skill. All years already seen; subsets are diagnostic, not cash-path backtests.
- **Primary-source review:** jump-news type, held levels, temporary liquidity pressure, residual reversal and changepoint models. Current candles do not provide news arrival/type, signed order flow, depth or constituent residuals. No unavailable information invented; no claim US/FX/futures evidence establishes NIFTY option profits.
- **New fixed tests (source freeze a45eadd):** DMI→held VWAP pullback→confirmation, standalone after Rs200/lot: −1,166/+6,600/−6,329 (3/2/6 trades). Shock→two inside bars→continuation: +8,971/0/−1,352 (1/0/1). Neither passes; confirmation is too rare and unstable here. Combined freshRs250k yearly: main +16,371/+5,710/+30,540; pullback +12,092/+10,792/+14,046; flag +25,338/+5,710/+27,020. No independent-arm summation or runtime change.
- **Verification:** 21 fresh replays;77 focused tests pass,15 new; exact main parity and both old raw entries identical trade for trade. 532 records reconciled, zero unresolved/memo conflicts, max net error <Rs0.00005; correct datetime/gate/member/lot/cap checks. All699 cached sessions re-parsed from sealed raw candles and identical. Source/data/memo/control hashes pass; atlas291 modules/no diff; Production availability HTTP200.
- **Remaining:** keep additions out of runtime; unchanged2023 exam for predeclared candidates after verified acquisition; repair known inputs and measure costs; collect news/event arrival histories, point-in-time constituents or true depth before their related strategies. A funded debit-spread study needs its own two-leg/fill/fee/cash adapter and freeze. No threshold mining or failed-candidate expansion of the2023 exam.
- **Status/rollback:** Dev research pushed; freeze a45eadd; results fe94d2f; complete commands/evidence in the study VERIFICATION.md. No config, migration, broker-order authority, deployment or Production edits. Stop workers to roll back; retain failures. Dedicated `_local/` ignore rules protect private research inputs; owner's unrelated work preserved.


## October 31 — O31h: winning-case diagnosis and two follow-up entries frozen (Dev research)

- **Question:** when did O31g's failed complements earn, were those conditions visible at entry, and do related entry mechanisms improve them? Plan/source in `docs/research/simulation/2026-10-31-fno-conditional-followup/`. No application/Production changes.
- **Diagnosis:** 182 old raw trades checked with future-bar/today-daily mutations. DMI had34 wins/138; recovery17/44. Each has profitable months/trades, but NONE of22 described single entry-known conditions per family is positive in every year. Selecting a positive, >=8-trade condition on two years yields no eligible choice in any fold. These are exploratory subsets, not new replays or independent holdouts.
- **Sources/mechanisms:** primary literature separates information-driven continuation from temporary-pressure reversal; aggregate volume cannot reveal buyer/seller intent. Existing candles lack point-in-time news, signed order flow, depth and constituent residuals. No source's US/FX/futures results are presented as NIFTY-option profitability.
- **Frozen follow-up:** TWO entries, both below dailyADX30: DMI break→later VWAP touch/hold→separate confirmation; shock→two inside bars holding its half→continuation breakout. Mirrored directions, structural bounded stops, RUN exits, existing skip/cash/risk/lot/deadline contracts. Exact rules in configuration.json. 21 planned replays (seven books/year), including fresh main and both original raw controls.
- **Acceptance:** same strict all-year/sample/half-year/best-day/t checks as O31g, combined improvement EVERY year and fall<=main+1 point, source/data bindings, old raw trade-for-trade parity, financial reconciliation, no unresolved. All three years seen; a pass only allows prospective paper research. The 2023 exam stays unchanged/unscored.
- **Verification:** 15 focused new tests pass, including state ordering, timeout/invalidation, missing inputs, mirrored directions and every-prefix/changed-tail checks. Source freeze will be committed/pushed before new scoring. Atlas regeneration, replay reconciliation and result handoff remain.
- **Rollout/rollback/config:** research only; no config/migration/order authority/deploy. Stop research workers; preserve failures. Owner's existing dirty files/slices retained.


## October 31 — O31g complete: two additional F&O complements rejected (Dev research only)

- **Outcome:** 24 new replays on 699 archived NIFTY sessions, rules/source frozen and pushed in `86a4fd0` first. Neither intraday-DMI trend emergence nor confirmed shock recovery passes. [Report and concrete next work](research/simulation/2026-10-31-fno-complements/README.md); `results.json`, `crosschecks.json` preserve all outcomes. No runtime strategy change.
- **Results:** standalone one lot after Rs200/trade, 2024/25/26: DMI +1,795/−40,300/−37,112; recovery −6,376/−5,301/+10,932 (only nine recovery trades in 2026). Complete combined Rs250,000 yearly accounts: main +16,371/+5,710/+30,540; with DMI +10,053/−34,454/−38,704; with recovery +2,681/−566/+57,149. Do not add independent-arm profits or interpret more trades as improved earnings.
- **Verification:** 62 focused tests passed (13 new); all 24 books financially reconciled, zero unresolved positions or memo conflicts. Independent gate/member/lot/day-cap/time checks on 1,087 closed records; max net error <Rs0.00005. Main and prior TPB-put control parity exact. Dataset/source/daily/memo/control fingerprints rechecked; atlas regenerated (291 modules, no diff). Three guarded workers; Production availability checks HTTP200. No full-suite claim or profitability proof.
- **Limits:** modelled spreads/fills, normalized lot65, assumed extra costs and independent annual restarts. Actual sealed 2025 input has 56 negative-volume bars on four dates, preserved; source correction remains open. Pre-2024 daily warmup exists; the frozen 2023 intraday/options exam is unchanged, unopened and unscored.
- **Remaining, in order:** keep these failures out of runtime; obtain next-day history allowance/login and verify 2023 availability; score the EXISTING frozen exam once with its unchanged books/rule (TPB-put complement is still the stronger unqualified lead); resolve input defects and collect fresh paper/cost/reconciliation evidence. Optional later separate study: same fixed signals expressed as funded debit spreads, with a two-leg lifecycle/fee/cash adapter and frozen fresh evaluation. No borrowing, naked-short options or new real-order authority.
- **Rollout/config/migration:** none. Source/results are Dev research; Production untouched (read-only checkout `c97cb8c`). Results commit `e6bb57d`; pre-run freeze/source `86a4fd0`; checks and commands in the study VERIFICATION.md. Stop the research worker to roll back; retain finished evidence.


## October 31 — O31g: complementary F&O entry study frozen (Dev research only)

- **Problem:** find a causal entry for days the ADX-30 main book sits out, without repeating failed retest/fade/squeeze searches. TWO hypotheses: intraday DMI trend emergence and confirmed shock recovery, mirrored in both directions. All 2024–26 data is already seen.
- **Files/contracts:** `docs/research/simulation/2026-10-31-fno-complements/` (`PLAN.md`, `SOURCES.md`, `configuration.json`, `lab_gap.py`, `analyze_gap.py`, `test_gap.py`, `freeze.json`). Daily inputs are saved privately; datasets, runtime/research sources, settings, signal memos and reused random controls are fingerprinted before scoring. Existing 2023 exam is unchanged and unopened.
- **Acceptance:** baseline parity +16,371/+5,710/+30,540; causal clocks and financial reconciliation; standalone positive every year after Rs200/lot/trade, sample/half-year/best-day/random/weekly-t checks; combined net better every year with paired t>=2 and fall no more than main+1 percentage point. Every failure retained. Detailed fixed rule in PLAN.md/freeze.json.
- **Verification so far:** 13 focused mechanics/causality tests pass. Next: 24 exact/raw replays plus 60 previously recorded random controls; reconcile and document results. Raw one-lot diagnostic brakes are disabled, combined books retain shared cash and all main limits. Do not add independent-arm profits.
- **Rollout/rollback:** frozen offline research only; stop workers to roll back. No application source, config, migration, real-money activation, Production edit or deployment. A research pass would permit prospective paper evaluation only. Source identity is recorded immediately after the freeze commit.


## October 31 (evening) — O31e: the main book's weak spots, a new test, and a fixed NIFTY 2023 exam (research, Dev; nothing changed in the system)

- [x] Diagnosis; 15 changes, 15 specialists and 20 random books frozen, run and scored; NIFTY 2023 exam fixed.
- [ ] NIFTY 2023: owner's login, probe, download, seal, score once (`freeze-2023.json`).
- **Owner (Oct 31):** "situations where the strategy didn't perform the best. You identify those situations and in those situations, what better strategy we can put in that you search you implement a new test".
- **Files:** `docs/FNO_WEAK_SPOTS_2026-10-31.md` (the answer), `docs/research/fno/2026-10-31-weak-spots/` (`sides_w.py`, `run_diag.py`, `diagnose_w.py`, `lab_w.py`, `analyze_w.py`, `report_w.py`, tests, `freeze.json`, `freeze-2023.json`, results, README).
- **Commits:** freeze `e6a7c78`; results and write-up in the commit recording this section. Pushed to Dev. **Not deployed; Production stays at release `c97cb8c`.** No runtime file changed in O31e.
- **Verification:** 201 replays, `check_book` 0 problems; parity with the main book asserted; 8 study tests pass (every new entry and reading causal); the write-up's figures checked against the stored results by script.
- **Results (found by looking, three seen years):**
  - Weak spots inside the main book, one lot after Rs 200: calls -7,662, puts +50,833, each year the same sign; EFF -13,956 on 71 of 120 trades; entries behind VWAP -13,525; big-gap days -5,590.
  - Sit-out days are 87% of sessions. Calls -1,24,270; entries in the gap's direction -1,47,646; afternoon entries negative every year. 0 of 116 stored strategies earn every year; puts alone 3.
  - Strict rule: no change and no specialist passes. Exact with the cost in the path: main +16,371 / +5,710 / +30,540; main + TPB puts on sit-out days +15,337 / +47,892 / +77,233 (better_balance, t 1.73); puts only from ADX 25 +24,293 / +31,699 / +68,432 (better every year, t 1.34); main without EFF +12,558 / +27,328 / +26,136, worst fall 3.7%, about 17 trades a year. TPB buying puts alone: +13,199 / +27,831 / +23,559, t 1.89 against the required 2.
  - The last-half-hour effect loses most: -1,18,237 per lot. CPR, first-hour range, Supertrend, gap fade and range expansion do not pass.
  - Random entries show almost no put-call gap (-84,856 against -81,952 on sit-out days). Never equate these replays with a profitable strategy.
- **Decisions:** no engine change from O31e; the main book stays as the owner asked. A one-sided book's risk in a long calm rise is unmeasured, so the NIFTY 2023 exam is fixed in `freeze-2023.json` before any 2023 data exists.
- **Config and migration:** none.
- **Remaining:** owner's word to merge and deploy O31d (PR open); owner's ICICI login, then a 2023 probe and download by the download agent (not probed; needs `download2023.py` and a mirror path like `lab_f.py`'s); score the 2023 exam once; Kite renewal; Rs 15,000 setting.

## October 31 (evening) — O31d: the main F&O book is now four strategies + skip rule + ADX 30 (Dev; not deployed)

- [x] Engine change, tests, full suite, parity on all three years.
- [ ] Owner's word to merge and deploy (PR to `evolve/smart-strategies`, then the release runbook).
- **Owner (Oct 31):** "whatever you think we should improve you go ahead and do it. The lot limit the strategies, everything and the best strategy that we have come up with that has been consistent. At least you put that as a main strategy". This overrules O31c's frozen call (real money stays on the old book, both on paper): it is the owner's decision, recorded as such.
- **Problem:** the live book (`UNION_ADX`, ADX 25, no entry-location check) is the weakest setup tested over three years.
- **Files and contracts:** `python-engine/config.py` (`FNO_BOOK_ADX_MIN` default 30, new `FNO_BOOK_MAX_STRETCH` default 0.5), `python-engine/fno_book.py` (`entry_stretch`; `book_signal` passes over a stretched first signal under gate ADX, reason `stretched:<strategy>`), `python-engine/tests/test_fno_book.py`, `docs/research/fno/2026-10-31-final-book/parity_engine.py`.
- **Behaviour:** only the ADX book changes. A stretched first signal means no entry on that tick, as in the research; a later bar may still enter. Unknown inputs (no six opening bars, no range, no earlier session) do not block. SENSEX paper uses the same rule on its own prices with NIFTY's volume, as its other signals do; the research tested NIFTY only. Lots (2, 3 once proven), exits, brakes, and the real-money test's mirroring are unchanged. `fno_live_test` needs no change: it follows the paper book.
- **Acceptance checks:** `tests/test_fno_book.py` 32 passed. Full engine suite in two runs: 3,210 + 2,691 passed, 1 + 3 skipped, 0 failed. Parity on the sealed data: 92,268 bar readings of `entry_stretch` against the research's `stretch_at`, 0 different; replays of the candidate through the engine's function identical to the stored replays in all three years (25, 50 and 33 trades).
- **Status:** committed and pushed to Dev. **Not merged, not deployed; Production stays at release `c97cb8c`.** Merge and deploy need the owner's explicit word.
- **Config and migration:** no migration. New setting with a default. Rollback by env: `FNO_BOOK_ADX_MIN=25`, `FNO_BOOK_MAX_STRETCH=0`.
- **Effect to expect:** far fewer trades (about 38 a year in replays). If ADX is under 30 on a morning, the 09:30 owner alert says the book sits out, and the real-money test sits out with it, so the Nov 2-6 test may gather few or no fills. The evidence stays replay evidence; never equate it with a profitable strategy.
- **The old book as a comparison:** the monthly forward replay frozen in `docs/FNO_FINAL_STRATEGY_2026-10-31.md` section 6 keeps scoring `SKIP|none` and `BASE`. `fno_signals` records `stretched:` and `adx_low:` rejections, and `fno_regime_gate` records each morning's ADX. Those research freezes bind the engine files, so run them from a worktree at `cb1e9b2`; the strategy code they replay is research code and did not change.
- **Remaining:** owner's go-ahead to merge and deploy; Kite renewal; Rs 15,000 setting; O31e (the search for the situations this book does worst in).

## October 31 (afternoon) — O31b/O31c: the final book at today's lot limits (research, Dev; nothing changed in the system)

- [x] Lot limit tested; 46 single changes; plateau check; final call recorded; forward check frozen.
- [ ] Owner: overrule Monday's book? Rs 15,000? Kite renewal.
- [ ] Monthly forward replay of `SKIP|none`, `BASE`, `ADX|30` from Oct 29 sessions (write-up section 6).
- **Owner (Oct 31):** "how do we improve it? ... We should have a lot limit as original as we have now go ahead test that and in general, give me a overall output of what do you think? Should we have as a final features and option strategy and one that will be consistent and ensure that losses are less".
- **Files:** `docs/FNO_FINAL_STRATEGY_2026-10-31.md` (the answer), `docs/research/fno/2026-10-31-final-book/` (`lab_o.py`, `lab_o2.py`, `analyze_o.py`, `analyze_o2.py`, `report_o.py`, tests, freezes, results, README).
- **Commits:** O31b freeze `9977e71`, results `4d7b100`; O31c freeze `dca512d`; write-up in the commit recording this section. Pushed to Dev. **Not deployed; Production stays at release `c97cb8c`.** Engine unchanged.
- **Verification:** 403 exact replays, `check_book` 0 problems; parity with the 2024 exam and O30r figures asserted; 11 study tests pass; the write-up's figures checked against the stored results by script.
- **Results (Rs 2.5 lakh, each year alone, cost in the path):**
  - Lot limit: today's (2, 3 once proven) is best: -219 / +4,805 / +47,333. 1 lot +35,669, 2 lots +48,840, 3 lots +46,587, 5 lots +39,842 over the three years.
  - O31b: none of 46 single changes helped in every year; choosing on two years lost to no change on the third, all three times.
  - O31c, by the rules fixed in advance: the skip rule failed its plateau test (limit 0.65 missed by Rs 816) and ADX 30 failed its (ADX 28 lost 2,456 in 2024; ADX 27's fall is larger). Frozen call: **the book as live today; both on paper only.**
  - Beyond the frozen call, descriptive: the rule beats no rule in 28 of 30 surface cells; entries inside the limit earn and those beyond lose in every bucket; ADX 30, 32 and 35 are positive in all three years. Candidate: four + rule + ADX 30: +16,371 / +5,710 / +30,540, worst fall 7.5%, one account 2,99,454 (fall 7.8%), worst month -3,673 per lot, 21 of 148 weeks traded. Not proof. Never equate these replays with a profitable strategy.
- **Decisions:** no runtime change. Monday's real-money test stays on today's book at one lot; this reverses the exam page's recommendation to add the rule first. Rs 15,000 stays recommended. Forward check frozen in the write-up's section 6.
- **Config and migration:** none. To switch later: `FNO_BOOK_ADX_MIN=30` is a setting; the skip rule needs engine code, tests and a deploy.
- **Remaining:** the owner may overrule for Monday; Kite renewal; Nov 2-6 real fills replace the assumed Rs 200; monthly forward replays from Oct 29 sessions after the owner's ICICI login; forward panels Nov 27; SENSEX remainder.

## October 31 — O31: the one-time NIFTY 2024 exam scored (research, Dev; nothing changed in the system)

- [x] 2024 data sealed and fingerprinted before any replay; sheets 1, 2, 3 run and scored once, in order; results written up; method and template updated.
- [ ] Owner: stretched-entry rule in the live book and the Nov 2 test? Rs 15,000? Kite renewal.
- **Owner (Oct 31):** "The 2024 days is there now run our test in it. Also I hope we have documentation on how to run the test, give me that too".
- **Files:** `docs/FNO_2024_EXAM_2026-10-31.md` (the results), `docs/research/fno/2026-10-31-exam-2024/` (`report_x.py`, `report.json`, README), `2026-10-30-day-router/data-binding-2024.json`, `results-2024.json` in the day-router, earning-power and risk-spectrum studies, `docs/FNO_YEAR_DATA_TESTING_METHOD.md` (section 14 rewritten; ledger: 2024 is now seen), `docs/research/fno/study_template/` (now all three years).
- **Commits:** data binding `d1da1dc`, before any replay; results and documents in the commit recording this section. Pushed to Dev. **Not deployed; Production stays at release `c97cb8c`.** Engine unchanged.
- **Verification:** dataset, manifest and mirror hashes unchanged; three books identical trade for trade across separately run sheets; 30,854 trades read, 0 outside 2024, 0 on expiry days; each sheet's rule re-applied reproduces its stored verdict; `check_book` 0 problems on sheet 3; every verdict unchanged without the two half-days; the ADX gate matches an independent calculation; daily bars match known closes; template bindings, January plumbing in all three years and the three-year analysis proven; exam and template tests pass.
- **Results:** sheet 1: TPB-on-no-trend-days candidate failed (-26,783 against +21,762 per lot), `ROBUST_CORE` failed (-30,004), "positive in both years" did not carry (1 of 14). Sheet 2: the stretched-entry rule held (better on 3 of 3 books, random median -11,554 to -5,525); only `LIVE|skip` passed at 3 lots (+16,344, fall 15.0%). Sheet 3: the pick failed (-60,581, fall 38.6%).
- **Three years, per lot, after Rs 200 per trade:** four + rule +8,436 / +8,369 / +42,324, the only book tested positive in all three; live book -838 / -27,329 / +59,712; TPB alone -36,884 / +15,294 / +25,056. Rupees on Rs 2.5 lakh with the cost in the path, today's limits: four + rule -219 / +4,805 / +47,333; live book -33,726 / -38,681 / +61,674. Weekly t for four + rule 2.04, or 1.19 after cost; without each year's best day and after cost, +2,043 per lot. Never equate these replays with a profitable strategy.
- **One lot:** in 2026, 49% of paper trades cost over Rs 12,500 for one lot, 33% over Rs 15,000, 7% over Rs 20,000. Chance of ending below the Rs 7,000 floor in 20 sessions after cost: live book 15.1% at Rs 12,500, 7.5% at Rs 15,000; with the rule 5.6% and 0.8%.
- **Decisions:** no runtime change. The owner decides whether the stretched-entry rule enters the live book and the Nov 2 test (recommended, behind a switch; needs Dev, PR and deploy with go-ahead) and whether to use Rs 15,000 (recommended). Not adopted: TPB on no-trend days, more lots, the no-cap level.
- **Config and migration:** none.
- **Remaining:** the owner's two calls above; Kite renewal before Monday; real fills from Nov 2; forward panels Nov 27; SENSEX download remainder (1,673 requests). NIFTY 2024 can never be an unseen test again.

## October 30 (late) — O30r: the risk spectrum from today's level to all-in, and the final verdict (research, Dev; nothing changed in the system)

- [x] O30r frozen, run, proven, written up; 2024 sheet 3 frozen before any 2024 data.
- [ ] 2024 exam: sheets 1, 2, 3 (needs the owner's login and the download).
- **Owner (Oct 30):** "are we being too conservative? ... test multiple parameters ... from the conservative we have right now ... to more radical that can loose everything in one shot ... tell me which level of conservativeness felt the best in the 2 years", then "tell me the final verdict on what days or trends what best strategy we have ... is our system atleast generally profitable?".
- **Files:** `docs/FNO_RISK_SPECTRUM_VERDICT_2026-10-30.md` (the verdict), `docs/research/fno/2026-10-30-risk-spectrum/` (`lab_r.py`, `analyze_r.py`, `verdict_r.py`, `exam_r.py`, tests, freezes, results), `docs/FNO_YEAR_DATA_TESTING_METHOD.md` section 15.
- **Commits:** freeze `8fd8de8`; results + 2024 sheet 3 `bc5a93a`. Pushed to Dev. **Not deployed; Production stays at release `c97cb8c`.**
- **Verification:** 692 exact replays, `check_book` found 0 problems; `SHIPPED|AS` reproduces the stored rupees exactly; samples replayed twice are identical; 13 study tests pass.
- **Results (with Rs 200 per lot per trade + Rs 5 per lot of order size in the path, an assumption):**
  - Balanced pick: TPB + skip-stretched at 2% (Rs 5,000) risk, no lot cap, no brakes: +61,417 / +31,346, Rs 2.5L to 3,49,696, fall 21%. Second: the same at today's limits: +37,320 / +22,413, 3,29,141, fall 12%. Most money: 5%, 4,15,516, fall 51%. 25%: 31,351. All-in, no stops: 2,361.
  - Today's live book at today's limits: -38,681 / +61,674, and it stops itself in March 2025. With the rule: +4,805 / +47,333.
  - By day: big trend days earn for nearly every strategy; EFF earns on big two-way days; nothing is reliable on sideways days (1 of 116 positive in both years).
  - TPB + rule, per lot, as replayed / +Rs 200: 16 / 14 of 22 months green, 16 / 14 of 20 three-month windows, weekly t 2.43 / 1.63. The best of 20 random books is +1,222.
- **Decisions:** no runtime change. Lots not raised. Risk per trade stays Rs 5,000. The pick goes to the 2024 exam; the owner decides afterwards, including whether the Nov 2 test should trade the rule.
- **Config and migration:** none.
- **Remaining:** owner's ICICI login; NIFTY 2024 download; sheets 1, 2, 3 in that order. Never equate these replays with a profitable strategy.

## October 30 (night) — O30s: rupees on Rs 2.5 lakh, what size costs, and the pass-over-stretched rule (research, Dev; nothing changed in the system)

- [x] O30s frozen, run, exact-replayed, written up; 2024 sheet 2 frozen before any 2024 data.
- [ ] 2024 exam: sheet 1, then sheet 2 (needs the owner's login and the download).
- **Owner (Oct 30):** "so many people earn literally lakhs in single days ... why can the system not even earn 2 lakhs in any single year? is it because of our conservativeness? ... search and make combinations and test it out ... tell me how much tradeoff".
- **Problem:** every earlier F&O study was per lot. Nothing measured rupees on the book, what size costs, or the fall that comes with it.
- **Files:** `docs/FNO_EARNING_POWER_2026-10-30.md` (the plain write-up), `docs/research/fno/2026-10-30-earning-power/` (`lab_s.py`, `analyze_s.py`, `reference_s.py`, `report_s.py`, `lab_s2.py`, `analyze_s2.py`, `report_s2.py`, `exact_s.py`, `exam_s.py`, tests, freezes, results), `docs/FNO_YEAR_DATA_TESTING_METHOD.md` section 15 (the method).
- **Commits:** freeze `045351b`; results + Tier 2 freeze `fd8e4c1`; Tier 2 results + 2024 sheet 2 `ff08fca`. All pushed to Dev. **Not deployed; Production stays at release `c97cb8c`, which runs the `a461bde` engine (PR #125 added research and docs only).**
- **Verification:** 25 study tests pass. Shipped-mode references reproduce exactly (+271 / +80,912, +34,517 / +80,232, +36,694 / +42,056). The simulator's shipped sizing is within Rs 2,416 a year and one trade of the stored replays.
- **Results:**
  - The book uses 4-7% of the money per trade by design. Size alone fails: LIVE at 3 lots, no brakes, -34,479 in 2025 (-1,25,079 after Rs 200 per lot per trade); LIVE + add at 6 lots, exact, +5,79,750 in 2026 (best day 1,38,943) and -2,11,891 in 2025 (85% fall).
  - 71 of 5,168 combinations pass the frozen rule, 67 of them TPB alone. Frozen pick: TPB + engine add, 3 lots, half when stretched, +61,695 / +65,438 after the extra cost. Choosing on one year fails.
  - Feb 1, 2026 (Budget Sunday) is 58% of the live book's 2026 (+47,288 of +80,912 per lot).
  - RETEST, FAILCONF, SQUEEZE, longer holds and side-by-side slots fail. Option selling (information only) lost in both years in its common form.
  - **Tier 2, found by looking: pass over an entry stretched >= 0.5 from VWAP.** Exact, per lot: LIVE +27,769 / +55,524, BEST +56,904 / +51,885, TPB +52,230 / +45,652, all positive after Rs 200 per trade. Only TPB passes the strict frozen test; LIVE and BEST lose about Rs 25,000 of 2026, mostly one Budget-day trade. Random books gain too.
- **Decisions:** no runtime change, lots not raised, the Nov 2 test stays one lot. The rule goes to the 2024 exam; adding it to the book is the owner's call afterwards.
- **Config and migration:** none.
- **Remaining:** owner's ICICI login on Oct 31; NIFTY 2024 download; sheet 1 (`analyze_f.py`), then sheet 2 (`exam_s.py run`, `score`), which has not been run because no 2024 data exists. A live version of the rule would be Dev -> PR -> deploy on the owner's word. Never equate these replays with a profitable strategy.

## October 30 - O30q losing-session diagnosis and primary-source strategy review complete (research only; source/results ad9a787)

- **Result:** historical live-policy replay: 57 losing / 100 active sessions across 451 sessions. Small full-day ranges and low-net-progress paths recur in both years; entry stretch and a larger prior-day range associate with higher loss rates across four half-years. Hindsight labels are not entry rules. [Plain-language report, mechanisms and literature](research/fno/2026-10-30-loss-day-review/README.md).
- **Counter-patterns:** 5/16 identical FADE and 5/16 VWAP-reversion variants positive on LIVE losing-date subsets in both years; 0 in either family positive on both complete years. Independent-book hindsight overlap is not a deployable hedge or additive P&L.
- **Priorities:** after data repair, predeclare at most two new studies: second-chance breakout/retest continuation and confirmed failed-break/retest reversal, tested over all sessions with missed winners and shared cash/risk. Compression-release and option-payoff-aware/defined-risk expression are lower-priority separate hypotheses, subject to current authority/capital constraints.
- **Verification:** +271/+80,912 historical reference totals reproduced; daily/trade/session sums, both sealed data hashes, completed-bar causality and outcome partition checks pass. Quality sensitivity and four-half comparisons included; 2025 remains provisional. No new strategy replay, 2024 access, Production edit, config/migration change or deployment. Production availability HTTP 200 checked after the reported outage; no restart performed.
- **Files:** `diagnose.py`, `crosscheck.py`, `diagnosis.json`, `crosschecks.json`, `configuration.json`, `PLAN.md`, `SOURCES.md`, `README.md`; per-trade/day details ignored under `_local/`. Raw evidence preserved. Remaining: provider-volume verification, exact Rs12,500 one-lot replay and fresh prospective qualification before any runtime proposal.

## October 30 - O30n/O30p complete: 14 offspring rejected; fix evidence before more search

- **Dev only:** micro study freeze b8ed28d/results 8caea0c; option-depth freeze 75358a6. Fourteen candidate definitions replayed on both seen years, with live/TPB/best references and 20 random controls. Exact live parity +271/+80,912 per lot. No Production/code/config/capital change. [Full results and prioritised plan](research/fno/2026-10-30-option-depth/README.md).
- **Learning:** no candidate beats its parent robustly across years. TPB retains positive stressed net; extra exits/entries or different delta did not improve both years. Total P&L is not the same as a robust or affordable owner-account return.
- **New blocker:** 162 negative-volume raw candles; 56 present in sealed 2025 input, zero in sealed 2026. Results provisional; 139 request keys recorded outside Git for next-allowance provider verification/reacquisition. Preserve raw data; never guess corrections or overwrite old seals.
- [ ] Data-quality verification, versioned repair and reference/sensitivity replays before any qualification; retain missing-market-window reasons.
- [ ] Exact Rs12,500 one-lot cash/reservation/exit replay; existing weekly calculations are filtered-parent proxies.
- [ ] Existing frozen 2024 exam once, then prospective quote/depth evidence; no 2024 retuning or runtime promotion on these results.
- [ ] Verify partner-specific data freshness, session and delivery receipts independently of owner subscription/HTTP health; partner-first quote/history source confirmed in code.
- **Download completed for today's allowance:** NIFTY 2025 complete; SENSEX options 1,736/4,057 (2,321 remain); exactly 4,800 calls, stopped. Two local downloader bugs fixed with five offline checks; 32 empty bad-scope attempts quarantined, ledger retained. Full execution receipt outside Git in sentinel-operations/breeze-history-20261029/RUN_RECEIPT_20261030.md. No unattended downloader remains.

## October 30 - O30n micro-adaptive research complete (freeze b8ed28d; Dev only)

- **Result:** all eight declared offspring fail; 62 book/year evaluations complete, exact live baseline +271/+80,912 per lot. Eight focused tests pass. [Full results and learning](research/fno/2026-10-30-micro-adaptation/README.md).
- **Learning:** extra VWAP exits reduced TPB profit; reclaim added trades but lost in 2025. TPB already has 120-minute / 2-ATR exits (RUN control reproduces it). TPB is positive under Rs200/trade stress in both years; the prior highest-net blend is negative after that stress in 2025.
- **Remaining:** option-selection follow-up if supported; exact Rs12,500 one-lot replay (existing weekly figures are proxies); unchanged frozen 2024 exam and prospective quote/depth checks. No new strategy is qualified by this round.
- **Status/rollout:** research only; no engine/config/schema change or Production action. Both sealed data hashes verified. Failed offspring preserved; no retuning this freeze.

## October 30 — O30 documentation: the Oct 29–30 research summary, the year-data testing method, a study template and the 2024 scorer (docs + research tooling, Dev; nothing changed in the system)

- [x] Summary, method, template, slice tool and the 2024 scorer committed.
- **Owner (Oct 30):** "what all strategies you have done and everything about the testing and what issues happened in our strategy why it failed in one year and worked in another ... give me the documentation for how you did the testing the methodology for that, so if some other agent does that they can easily do the testing".
- **New:**
  - `docs/FNO_RESEARCH_2026-10-30_SUMMARY.md`: every study and strategy, results, why one year worked and the other failed, the over-tuning guard, the issues, next steps, and where everything is.
  - `docs/FNO_YEAR_DATA_TESTING_METHOD.md`: data, the replay stack, module chain and year selection, how to express and add a strategy, the 12-step protocol, metrics, honesty checks, the window ledger, pitfalls, and the 2024 exam.
  - `docs/research/fno/study_template/` (`lab_x.py`, `analyze_x.py`, `test_lab_x.py`): an example entry wired through the whole chain. Its 2 tests pass, and its January 2025 plumbing run takes 15 trades.
  - `docs/research/fno/run_slice.py`: bounded foreground slices. It was tested on a job that finishes and on a job that gets stopped.
  - `docs/research/fno/2026-10-30-day-router/analyze_f.py`: the `RULE_2024` scorer, committed before any 2024 data exists.
- **Updated:**
  - `docs/FNO_STRATEGY_TESTING_PLAYBOOK.md`: a pointer, and §8's ledger marked superseded.
  - `docs/RESEARCH_TESTING_METHOD.md`: a pointer, and the F&O ledger row.
- **Config and migration:** none. Nothing is deployed.

## October 30 — O30m Kind-of-day router over a 134-strategy library, and the NIFTY 2024 exam freeze (research, Dev: freeze 2bcec04, routers 33947f2, 2024 freeze 2a57ede; the router fails the cross-year check, the trend pullback is the one robust family; nothing changed)

- [x] Library freeze `2bcec04` → library replays → the cross-year check (routers `33947f2`) → exact routers, persistence, and the 2024 freeze `2a57ede`.
- **Results (`docs/research/fno/2026-10-30-day-router/README.md`, per lot):**
  - **No kind-of-day router passes.** Chosen on one year, each of the six partitions loses on the other year (−₹5k to −₹79k), often below random routers.
  - **Exact replays:** the router chosen on 2026 makes +₹1,10,602 there and −₹34,803 on 2025.
  - **Persistence:** the 2025 vs 2026 rank correlation over 114 strategies is 0.12 (−0.36 to 0.18 inside kinds of day). 14 strategies are positive in both years, mostly trend-pullback variants, and 0 of 20 random books are.
  - **ROBUST_CORE** (TPB, two pullback genomes, SHIPPED): +₹78,830 over both years, no better than TPB alone (+₹78,750, max DD ₹22,896).
  - **Best book:** the O30c candidate, live + TPB on closed days, at +₹1,14,748.
- **2024 exam:** frozen in `freeze-2024.json` (23 books, RULE_2024) with `lab_f.py` (mirror24 / export24 / warm24 / run).
  - It runs after `download2024.py`, which is new in `sentinel-operations/breeze-history-20261029` with a 2024 calendar checked offline; DOWNLOAD_GUIDE §0.
  - The engine must be unchanged since O29i, or the run must come from a worktree at `2a57ede`.
- [ ] The 2024 download and exam (Oct 31), then the owner's call on the TPB case before the real-money week.

## October 30 — O30c Why the live book broke even on 2025, and case rules tested on both NIFTY years (research, Dev: freezes a98b1f5 + b0defde, results committed; one case nearly passes: TPB trades on the days the ADX gate is closed; nothing changed)

- [x] Tier 1 freeze `a98b1f5` before any case replay; results, investigation and the Tier 2 freeze `b0defde`; Tier 2 results committed.
- **Why it failed on 2025 (`docs/research/fno/2026-10-30-case-study/README.md`, per lot):**
  - EFF lost −₹21,796 inside the live book, after +₹29,629 in 2026.
  - The ADX gate kept TPB out of its best 2025 days: TPB made +₹31,869 on the closed days.
  - 2026 fell on 77% of days and 2025 rose on 55%. The book's puts paid in both years; its calls lost in 2025 (−₹27,214).
- **Tier 1** (15 cases fixed before the investigation; the rule: beat the base in both years and not be worse in 3 of 4 half-years):
  - **TPB trades on the gate's closed days:** +₹34,246 in 2025 and −₹680 in 2026; both years +₹1,14,748 against +₹81,183. It misses the rule by ₹680 and is the one real candidate.
  - **Trend-direction cases and the other day gates** help one year and hurt the other.
  - **TPB first on the ungated four** passes, but by a small amount.
- **Tier 2** (cases from the investigation; in-sample): breakouts only with the trend, entries only 10:00–14:00, and the 20-day-move gate. None beats the candidate, even in-sample. Slicing patterns did not survive being built into the book.
- **Next clean test:** NIFTY 2024 (unseen; about 4,500 Breeze requests), then the forward panel. The rule (frozen in `freeze-tier2.json`): beat the live book over the year and not be worse in either half.
- [ ] Owner's call on "TPB on the closed days"; the NIFTY 2024 download and clean test.

## October 30 — O30 NIFTY 2025 clean test of the 2026 strategies (research, Dev: freeze 7d9eeb3, results committed; the ADX gate and the sideways fades do not hold on 2025, TPB alone is positive in both years; nothing changed)

- [x] NIFTY 2025 downloaded (another agent, Oct 30 06:12–07:27 IST, 3,949 requests). `verify_download.py` was clean: 3,585 option requests ok, 0 expiry mismatches.
- [x] Freeze `7d9eeb3` committed before any 2025 replay; 76 replays; results committed.
- **Results (per lot of 65; `docs/research/fno/2026-10-30-nifty-2025-test/README.md`):**
  - **The live UNION_ADX made +₹271 on 2025** (138 trades, max DD ₹31,482, 4 green / 4 red months). It loses to UNION without the gate (+₹27,140) and to UNION_DRIVE (+₹64,712), so the trend book does not hold.
  - **The sideways fades lost on 2025's sideways days:** FADE −₹14,518 and PDL_FADE −₹12,775 (the random books' median was −₹22,894). UNION_ADX + FADE made −₹14,248, so the fade is not recommended.
  - **TPB alone was positive in both years:** always on +₹36,694 on 2025 (+₹78,750 with 2026); at ADX ≥ 20 +₹24,680 (+₹79,496 with 2026, max DD ₹14,966, the smallest).
  - **Both years together:** UNION_ADX +₹81,183, all of it from 2026. UNION_DRIVE +₹72,000 (max DD ₹57,189). The ranking flips between years.
  - **Caveat:** candles came out about ₹100–200 per trade per lot better than the recorded quotes (O29f), so books with many trades are flattered most.
- [ ] Owner's call: keep UNION_ADX, return to UNION_DRIVE (environment only), or move to a TPB-only book (engine change) before Nov 2. The fade on sideways days is not recommended.

## October 29 — Rollout receipt O29h (Production a461bde)

- **Merges:** PR #123 (O29f/O29g research, O29h UNION_ADX, O29i freeze) merged at 17:23 IST as a51c791 and deployed. PR #124 (the 09:30 read follow-up, cfe83dc) merged at 17:32 as a461bde.
- **Deploy (on the owner's Oct 29 go-ahead), per the runbook:** the Production checkout was fast-forwarded and stamped with `SENTINEL_RELEASE_SHA` / `SENTINEL_BUILD_UTC`. node-gateway, python-engine and agent were built one at a time and recreated, and nginx was restarted.
- **Verification:** `scripts/verify_deployment.py --expected-sha a461bde…` passed (receipt in `sentinel-operations/release-receipts/`), and local and public `/api/health` both return 200.
- **Engine, read-only:**
  - `FNO_BOOK=UNION_ADX` with ADX minimum 25, on for NIFTY and SENSEX; the gate is read from 09:30.
  - The cached NIFTY 50 daily candles give ADX 35.7 for Oct 30, so the book trades.
  - The real-money switch is off (₹12,500); no open F&O positions; no error lines since the restart.
- **Not done:** the runbook's full consistent data backup. The latest is Sep 11, and recent deploys have not taken one. This change only adds the table `fno_regime_gate`.
- [ ] Oct 30 after 09:30 (read-only): a `fno_regime_gate` row, the owner's `fno_book_adx_gate` Telegram line, and `strategy=` on any book entry.

## October 29 — O29i Sideways-day study (research only) (research, Dev: freeze d5b08c9, results committed; the failed-break fade helps on sideways days (in-sample), VWAP/RSI2 do not; nothing changed)

- [x] `lab_i.py`, `test_lab_i.py` (2 passed: every family causal); freeze committed before scoring.
- [ ] Results: see the study README. Nothing changes on paper or live because of a replay.
- **Results (in-sample, per lot, sideways days only; `docs/research/fno/2026-10-29-sideways-study/README.md`):**
  - **The failed opening-range break (FADE) helps:** 12 of 16 variants positive, H1 pick → H2 +₹6,752, H2 pick → H1 +₹12,533; the random median was −₹891 / −₹4,861. Best variant: +₹30,134, 119 trades, worst day −₹4,315.
  - **PDL_FADE helps, but small:** 8 of 8 positive, +₹553 / +₹2,869.
  - **VWAP_REVERT and RSI2 do not help.**
  - **Joined to UNION_ADX:** +₹111,046 per lot, 9 green / 1 red months, against +₹80,912 for UNION_ADX alone. The fade adds weekly activity (22 / 18 one-lot weeks, against 8 / 5).
- [ ] Owner's call: whether to add the fade on sideways days (at 1 lot). The NIFTY 2025 clean test of UNION_ADX and of the fade comes first.

## October 29 — O29h UNION_ADX trend gate (Dev commits 2279a2e + cfe83dc, pushed; deployed: Production a461bde (Oct 29, 17:34 IST, PR #123 + #124), verify_deployment passed; fno_book 27 + F&O 750 passed, research parity exact on 203 sessions, full suite 5867 passed / 4 skipped plus test_scheduler_closures_invoke 29 passed alone)

- [x] `fno_book` trend gate, orchestrator wiring, default `UNION_ADX`; tests 27 + F&O 750; research parity exact on 203 sessions.
- [ ] After the deploy, from Oct 30: one `fno_book_adx_gate` Telegram line before the first F&O entry window, a `fno_regime_gate` row for the session, and `adx_low`/`adx_unknown` reasons in `fno_signals` when the book sits out (read-only check).
- [ ] The NIFTY 2025 clean test of the gate (download 08:00 IST Oct 30, after the owner's ICICI login) and the owner's queued sideways-day strategy study.

## October 29 — O29g Why-study (research only) (research, Dev: freeze 9d450aa, results committed; in-sample: the ADX gate helps, the published ideas do not transfer; clean 2025 test next; nothing changed)

- [x] `features.py`, `lab_g.py` and `test_lab_g.py` (4 passed); freeze committed before scoring.
- [ ] Results: see the study README. Nothing changes on paper or live because of a replay.
- **Results (in-sample on the year, per lot; `docs/research/fno/2026-10-29-why-study/README.md`):**
  - **The gate:** with yesterday's ADX(14) ≥ 20/25 the strategies trade only in trending regimes and sit out the range-bound May–Aug.
    - TPB at ADX ≥ 20: +₹54,816, 36 trades, worst day −₹4,415, DD ₹7,641, 12 green / 2 red weeks.
    - All four at ADX ≥ 25: +₹80,912, 106 trades, 5 green / 1 red months.
    - For comparison, the live UNION_DRIVE made +₹7,288 (18 / 23 weeks).
  - **Two-fold check:** SHIPPED and OR20 pass both ways; EFF and TPB do not. On random-entry books the gate improved 13 of 20, but they still lose. Profit concentrates in Feb and Oct.
  - **The published ideas do not transfer:** NOISE_BAND at 30 min made −₹33,399, and LATE_MOMO flips sign between halves.
- [ ] Clean test on NIFTY 2025 (frozen books unchanged): download from 00:10 IST Oct 30, after the SENSEX remainder.
- [ ] Owner's call: the forward panel for TPB at ADX ≥ 20 and all four at ADX ≥ 25.

## October 29 — O29f Year genome (research only) (research, Dev: freeze 1b14225, results 0d1f6fa, pushed; verdict: the search fails, the live book loses on the unseen months; not deployed, nothing changed)

- [x] Breeze download tooling outside the repo; NIFTY Dec 2025 – Oct 2026 complete.
- [x] `yeardata.py`, `lab.py`, `test_lab.py` (8 passed); archive parity exact for all six books.
- [ ] SENSEX options: the download continues on Oct 30 after the owner's Breeze login (`login.py`; the session lasts one day).
- [ ] Results: see the study README. Nothing changes on paper or live because of a replay.
- **Results (1,842 replays; 08:36–15:24 IST Oct 29; `results.json`):**
  - **The search fails its frozen rule.** REAL out-of-sample (Apr 1 – Oct 28) made −₹16,870 on 89 trades, positive in only 1 of 4 folds, worst day −₹9,275. The live UNION_DRIVE made −₹17,801 on the same sessions and the NULL search −₹27,546. Every REAL pick made ₹77k–201k on its training months.
  - **The live book on the unseen Jan 1 – Sep 9:** UNION_DRIVE made −₹24,500 (−₹27,156 per lot), with 3 green and 6 red months, and was negative every month from Apr to Aug. At one lot it lost about ₹17–18k in each of May and July.
  - **Under the one-lot real-money rules over 44 weeks:** 17 weeks up and 21 down; the worst week ended at ₹8,379 from ₹15,000. On Sep–Oct it had been 26 of 27 up.
  - **Positive on the unseen months:** TPB alone made +₹14,677 (+₹19,768 per lot) and THEORY_NR +₹42,410 (+₹17,837 per lot). Only 1 of 20 random-entry books beat either. Both are picked after seeing 11 fixed books, so this is evidence, not proof.
  - **The FINAL pick** (TPB plus two momentum bursts, all on `trend5:LOW`) made +₹163,038 in-sample. It is a forward-test candidate only.
  - **Candles against recorded quotes (Sep 10 – Oct 26):** about ₹100–200 per trade per lot optimistic. The sizing differs (fresh pool about 1.8 lots against the archive's live history about 1.1).
  - **Interruptions:** Claude Code stopped the run twice for low memory. Production stayed healthy, and the run resumed from its saved replays.
- [ ] Owner's call: the Nov 2–6 real-money test, in light of the unseen-month result. Any forward panel for TPB, THEORY_NR or the FINAL pick is also the owner's call; nothing is changed.

## October 28 — Rollout receipt O29–O29e (Production 490bd1d)

- PR #121 (O29, O29b research, O29c, O29d) was merged by the owner at 21:07 IST (9233bcf). PR #122 (O29e) was merged at 21:15 (490bd1d).
- **Deploy:** Production fast-forwarded to 490bd1d. Following the runbook, `SENTINEL_RELEASE_SHA` and `SENTINEL_BUILD_UTC` were set, then node-gateway, python-engine and agent were built one at a time and recreated.
- **Verification:**
  - `scripts/verify_deployment.py --expected-sha 490bd1d…` passed. The receipt is in `sentinel-operations/release-receipts/`.
  - The first verification returned 502 because nginx kept the recreated gateway's old address. `docker compose restart nginx` fixed it, and the local and public `/api/health` both return 200.
- **Engine, read-only:**
  - `FNO_BOOK=UNION_DRIVE`, on for NIFTY and SENSEX, with seeds of 38 values each.
  - `fno_positions.strategy` is present, and the cash alert is present.
  - The real-money switch is off (₹12,500, run Nov 2–6). No open F&O positions; no error lines since start.
  - `fno_opening_drive` is created at the first 09:45 read on Oct 29.
- [ ] Oct 29 after 09:45 (read-only): check the `fno_opening_drive` rows for NIFTY and SENSEX, and that F&O entry messages carry `strategy=`.

## October 28 — O29e Book on SENSEX (paper) (Dev commit 95183ff, pushed; deployed: Production 490bd1d (Oct 28, 21:18 IST), verify_deployment passed (PR #122); fno_book + SENSEX tests 24 passed, F&O tests + NIFTY parity 700 passed, SENSEX parity 2 passed (30 trades exact))

- [x] `fno_book` per-underlying drive, SENSEX seed, the volume swap, orchestrator wiring; tests and SENSEX parity.
- [ ] After the deploy, from Oct 29: check that SENSEX rows appear in `fno_opening_drive` after 09:45 (read-only), and that SENSEX entries carry `strategy=`.
- [ ] The SENSEX book has no forward panel (the panels replay NIFTY only). Judge it from the paper book itself.

## October 28 — O29d Cash alert, one-lot and SENSEX checks (Dev commit 454a6d7 (research abfc27a, b9a9352), pushed; fno_live_test 35 passed, full suite 5852 passed / 4 skipped plus test_scheduler_closures_invoke 29 passed alone; deployed: Production 490bd1d (Oct 28, 21:18 IST), verify_deployment passed)

- [x] `fno_live_test` cash-short alert and the morning line; tests.
- [x] SENSEX check, frozen and scored (abfc27a, b9a9352): SENSEX unchanged.
- [ ] Owner: if ₹15,000 is deposited, set `FNO_LIVE_TEST_CAPITAL=15000` before Nov 2.
- [ ] Owner: a fade or mean-reversion book on two-way days is advice only. No change without the owner's call.

## October 28 — O29c Four-strategy NIFTY book (Dev commit 01fa551, pushed; fno_book 12 + F&O 731 passed, research parity 2 passed, full suite 5879 passed / 1 load-sensitive scheduler test (passes alone 3/3); deployed: Production 490bd1d (Oct 28, 21:18 IST), verify_deployment passed)

- [x] `fno_book` and its wiring, tests, and research parity (an exact trade match over 31 sessions).
- [ ] Owner: merge and deploy go-ahead. After the deploy, check that the engine starts and that the `fno_opening_drive` row for the day appears after 09:45 (`SELECT * FROM fno_opening_drive ORDER BY session_date DESC LIMIT 3`, read-only).
- [ ] After the first sessions: compare the paper book with forward panel C's UNION_DRIVE row (same strategy, replayed).
- [ ] Rollback if needed: `FNO_BOOK=SHIPPED` in the root `.env`, then restart the engine.

## October 28 — O29b Chop study and forward panel D (study 903f28f/e8d3ee5, panel D c02a997, pushed; research only, not deployed)

- [x] Study frozen, run and analysed. Panel D built, frozen, pinned and smoke-tested (bound == freeze; launcher exit 0).
- [ ] **Owner:** hook panel D into the 16:00 task (the agent's edit was blocked as persistence). In PowerShell:
  `Add-Content -Path "C:\Users\Urveesh\sentinel-operations\fno-forward-panel-20261028\run_panel.cmd" -Value 'call "C:\Users\Urveesh\sentinel-operations\fno-forward-panel-d-20261029\run_panel_d.cmd"' -Encoding ascii`
- [ ] Each evening: `C:\Users\Urveesh\sentinel-operations\fno-forward-panel-d-20261029\docs\research\fno\2026-10-29-forward-panel-d\_local\REPORT.md`
- [ ] Nov 27: read the frozen rule. Promotion is the owner's call, never in a proving week.

## October 28 — O29 Partner-watch fixes (Dev commit 0dbff8b, pushed; partner tests 159 passed, full engine suite 5868 passed / 4 skipped; deployed: Production 490bd1d (Oct 28, 21:18 IST), verify_deployment passed)

- [x] Cash refresh, first-read refusals plus plain trigger wording, carried sales in DAY and the report, and the next-session expiry close note, all in Dev with tests.
- [ ] Owner: merge and deploy when ready. It is not part of the paper or live F&O rules, so the proving week is unaffected.
- [ ] After deploy, on the first day with a top-up or overnight hold: check `partner_watch_report` and the DAY and REFUSED texts.
- [ ] Owner calls listed in the plan: the paper NIFTY pool floor, ₹12,500 against NIFTY lot costs, and the NIFTY-only panels.

## October 28 — O28b Forward panel C (research, Dev, commit `feaeae4`, pushed; pinned and hooked into the 16:00 task)

- [x] Built, frozen, pinned and hooked after panel B. The end-to-end launcher run passed (0 sessions before the open).
- [ ] Each evening: `C:\Users\Urveesh\sentinel-operations\fno-forward-panel-c-20261028\docs\research\fno\2026-10-28-forward-panel-c\_local\REPORT.md` (watch the extreme-loss alarm line).
- [ ] Nov 27: read the frozen rule. Promotion is the owner's call, never in a proving week.

## October 28 — O28 Regime router study (research, Dev, freeze `728cdf8`, results `d3b9a70`, pushed)

- [x] Frozen before scoring (`728cdf8`); parity exact for all four components; 252 replays; verdict `CONDITIONS_NOT_SHOWN_TO_ADD_VALUE`.
- [ ] Owner: decide whether `UNION` and `THEORY_DRIVE` go into a forward panel (research only; no paper or live change in the proving week).

## October 27 — O27h Trend-day pullback shadow (Dev, commit `faaf366`, pushed, deployed by PR #120 (`104485b`, Oct 27))

- [x] The shadow variant, its replay arm (exactly the lab's 14 trades), the owner message and the tests.
- [ ] Oct 28: the owner sees a message if the pullback signals (from 11:30). Forward panel B scores its full trade after 16:00, once the owner has registered the task.
- [ ] Nothing is promoted on one day; panel B's frozen rule is read after Nov 27.

## October 27 — O27f genome round 3 (done, Dev, freeze `3b8f9ef`, results and panel B freeze `0b529f2`, not pushed)

- [x] O27f lab, tests (7) and freeze committed before scoring (`3b8f9ef`); the frozen run is done (2,217 replays, parity gate passed); results are written up.
- [x] O27g forward panel B frozen before Oct 28, with 3 tests passing; pinned copy made; panel A's launcher calls it.
- [ ] Owner: register the 16:00 Mon–Fri task (`register_task.ps1` in the panel A pinned folder; it now runs both panels).
- [ ] Read both panel reports weekly. The frozen rules are read after Nov 27. Nothing is promoted on seen data or during a proving week.

## October 27 — O27e novel F&O entry families (research completed; Dev only)

- [Learning/results](research/simulation/2026-10-27-fno-novel-families/ANALYSIS.md)
  and [audit notes](research/simulation/2026-10-27-fno-novel-families/COMPLETION.md).
- Pre-score freeze: `3e2bcfe`; 121 genomes / 115 distinct A trade histories across
  three novel entry families. Exact CURRENT parity, 123 effective settings match.
- Efficiency break models +INR 31,063.33 versus shipped +10,801.09, but closed-trade
  drawdown 6,748.74 fails the frozen B risk cap. Neighbour sensitivity is fragile.
  Compression loses; failed auction has no eligible arm. No candidate qualifies.
- All dates seen; 29 archived sessions / 30 expected, September 18 unavailable.
  Eight sessions have recording gaps >180s. No untouched-validation/profit claim.
- Final regression: 57 pass, two existing warnings. Independent audit reconciles
  128 closed trade records and 121 arm metrics; frozen source/data remain intact.
- Generic skill REPORT is INVALID for its pre-freeze HEAD pin after the required
  freeze commit. Failure retained; separate source/input/raw-ledger audit passes.
- Research files and local commits only; no application, Production, settings,
  broker, paper rules, scheduler, pinned O27c panel, push or deployment changes.
- Remaining: separately approved prospective evidence; keep shipped rules.
- Rollback: ordinary Git removal of isolated research; no runtime caller imports it.

# Handover receipt and operator checklist

## October 27 — O27d F&O strategy testing playbook (Dev, commit `ed3b9fa`, not pushed)

- [x] `docs/FNO_STRATEGY_TESTING_PLAYBOOK.md`, reference scripts, and the method doc's pointer and F&O ledger row.
- [ ] Hand the playbook to any agent testing F&O strategies. A new forward panel must be frozen before its start date.

## October 27 — O27c F&O forward panel (Dev, commit `e6af14b`, not pushed)

- [x] Panel and rule frozen before Oct 28 (`docs/research/fno/2026-10-28-forward-panel/freeze.json`).
- [x] Tests: `tests/test_fno_forward_panel.py` (new, 3) with the evolution, grid, shadow and replay suites: 41 passed (2 existing third-party deprecation warnings), 36 s.
- [ ] Pinned copy and 16:00 IST (Monday–Friday) scheduled task: re-pinned for 16:00 by commit `3dc3342`; the pinned copy was rebuilt from it on Oct 27 at 20:20 IST (source and FNO settings hashes equal the freeze; `run_panel.cmd` ran end to end: export, 0 forward sessions, report, exit 0). The 16:00 IST Monday–Friday task is NOT registered yet: the agent's registration was refused by the permission check (persistence). The owner runs `register_task.ps1` from the pinned folder, or the agent runs `run_panel.cmd` on request.
- [ ] Weekly: read `C:\Users\Urveesh\sentinel-operations\fno-forward-panel-20261028\docs\research\fno\2026-10-28-forward-panel\_local\REPORT.md`. Nov 27: apply the frozen rule; the owner decides.

## October 27 — O27b F&O evolution round (Dev, freeze `3f97f2c`, results commit `080330d`, not pushed)

- [x] Web parameters reviewed: the stocks-in-play ORB (5–25 min ranges, RVOL > 1, ATR stop), Crabel's stretch and NR4/NR7, gap and VWAP filters, a time cutoff. Our own variation: an EMA 9/21 trend check.
- [x] What the winning days had in common (window A only) recorded in the study README.
- [x] Genes, GA, fitness, plateau and B check frozen before scoring (`docs/research/fno/2026-10-27-evolution/freeze.json`).
- [x] Tests: focused `tests/test_fno_evolution.py tests/test_fno_consistency_grid.py tests/test_fno_shadow.py tests/test_fno_policy_replay.py tests/test_preregistered_study_runner.py tests/test_fno_orchestrator.py`: 73 passed (2 existing third-party deprecation warnings), 39 s; the full suite runs before the results commit.
- [x] Run: verdict `NONE_PASSED_KEEP_SHIPPED`. The finalists earned +₹15k to +₹21k on A but made 0–1 trades on B (the EMA check refused late-October trends). Details are in the study README and `results.json`.
- [x] Full suite after the gene code, run beside the 10-worker evolution:
  - engine: 5,848 passed, 4 skipped, 1 failed (16 min 6 s); `scripts/tests` 287 passed.
  - The failure, `test_scheduler_closures_invoke.py::test_a_tick_that_waited_for_the_fast_exit_skips_when_another_tick_ran_meanwhile` (await count 2 vs 1), is timing-sensitive under full CPU load. Alone, still under load, it passed 2 of 3.
  - It does not touch `fno_shadow` or the research scripts.
- [ ] Make that scheduler test independent of CPU load (open).
- [ ] Owner decides on a forward-only replay of any passing genome. No paper or live change in the proving week.

## October 27 — O27 F&O consistency grid (Dev, freeze `d4cfb7e`, results commit `32f4271`, not pushed)

- [x] Read-only export of the Production archive, 29 sealed NIFTY sessions Sep 10 – Oct 26 (`_local/dataset/`, not in git).
- [x] Dev and Production `FNO_*` settings compared by per-key hash: all 123 equal (names only printed).
- [x] Grid and selection rule frozen before scoring (`docs/research/fno/2026-10-27-consistency-grid/freeze.json`).
- [x] Tests: focused suites `tests/test_fno_consistency_grid.py tests/test_fno_shadow.py tests/test_fno_policy_replay.py tests/test_preregistered_study_runner.py`: 35 passed (2 existing third-party deprecation warnings), 23 s; the full suite runs before the results commit.
- [x] Grid run (361 arms, 58 min, 6 workers; Production left running). Parity held.
  - Frozen verdict: `SHADOW_CANDIDATE` `OR20|LOCK_LATE|T75|TR1.5`, with 0 trades in B, so its check is empty (rule gap reported).
  - CURRENT ranks 27th of 32 eligible.
  - Details: study README.
- [x] Full suite after the grid code: engine 5,844 passed, 4 skipped, 0 failed (14 min 14 s, run alongside the grid); `scripts/tests` 287 passed.
- [ ] If an arm is recommended: the owner decides on a broker-free live shadow plus a forward replay. No paper or live change in the proving week.

## October 26 — O26e The O26d recheck's two gaps fixed (Dev, commit `1d99c12`, pushed, deployed by PR #119 (`3b945eb`, Oct 26))

- [x] Each research trade's terminal pass uses its own saved execution; legacy records never get the closing-auction model (F1).
- [x] Minute bars replace the stop-first result only when they cover the whole session with no gap over 5 minutes (F2).
- [x] Tests: full suite 6,123 passed, 1 failed, 4 skipped (11 min 26 s). The failure was a second queue-order test in `test_s5_provider_lanes.py` with the same Windows-clock assumption. All five queue-order tests now run at `QUEUE_RATE` 20/s; the file then passed 3 of 3 alone and 12 of 12 run four at a time. No engine code changed after the full run. Focused: tracker and mirror 52, shadow 25. The reviewer's recheck scenarios: 6 passed, and the 2 defect reproductions now fail.
- [x] PR #119 merged as `3b945eb` and deployed Oct 26, 21:35–21:44 IST: backups `quick_check=ok`, rollback images tagged, three images stamped and recreated one at a time, `verify_deployment` passed, switches unchanged (receipt in the plan).
- [ ] Confirm SEBI's December 7 CAS timings before that date.

## October 26 — O26d The independent review of O26–O26c fixed (Dev, commit `4205eef`, pushed, deployed by PR #119 (`3b945eb`, Oct 26))

- [x] Production runs `f9547c5` (PR #118); O26, O26b, O26c and O26d are Dev only.
- [x] Daily paper exits are ordered: open first, T1 before T2, stop before target after the open (the breakeven stop included); entry-day open unused; minute bars on days the daily bar cannot order (R1).
- [x] A partly filled opening order is sized as it fills; buy-time facts stay first known (R4).
- [x] Unknown warning evidence is left out, not counted as "no warning"; the score rule is its own frozen SPEC v2 (R2, R6).
- [x] The closing-auction 15:15 exit needs dated evidence (window 2026-08-03 to 2026-12-06, the stock in that day's archived F&O master) and is reported as modelled (R3).
- [x] Tests cannot reach the network by numeric address or asyncio either, in Python children too (R5).
- [x] The intermittent scheduler test: Windows' 15.6 ms clock; the tick now counts passes.
- [x] DAY's charges are labelled estimated.
- [x] Tests: full suite (`python -m pytest tests ../scripts -q`): 6,110 passed, 4 skipped, exit 0 (11 min 24 s). The first full run had 2 failures, both explained and fixed (HIGHLOW-1's expectation; the lanes test's timing). Focused: tracker and mirror 48, partner watch and score 130, closing auction and replay 50, scheduler 29, network guard 11.
- [ ] Rollout with the next PR (owner's go-ahead): engine only; no setting.
- [ ] Confirm SEBI's December 7 CAS timings before that date.
- [ ] Owner: Oct 26's 22 censored research trades stay censored unless you want a backfill.
- [ ] Next session: SADHNANIQ should close once in each Smart book.

## October 26 — O26c The Oct 26 audit's findings fixed; DAY charges and refusal size (Dev, commit `a848bcb`, pushed, deployed by PR #119 (`3b945eb`, Oct 26))

- [x] Production runs `f9547c5` (PR #118); O26, O26b and O26c are Dev only.
- [x] A halt tripped while a buy's cash is read stops the buy before the POST and gives its hold back (O26-H1).
- [x] A check whose prices went old during its database claim is worked out again, not sent (O26-C1); future read/receipt clocks are INVALID (O26-C2).
- [x] Closing-auction (F&O) stocks get their 15:15 research exit at the 15:00 close (runtime and replay); before, every one was censored (O26-R1).
- [x] The daily paper tracker takes the stop when a bar touches both, and stops the rest after T1 (O26-P1).
- [x] F&O passes run to 15:39 while a position is open (O26-M1).
- [x] The 409s were Dev's test suite polling the real partner bot; tests now have fake tokens and no network (O26-T1).
- [x] DAY shows the charges; a buy refused for funds shows its share of the cash.
- [x] Tests: Dev (Windows venv) full engine + scripts suites: 6,069 passed, 4 skipped, exit 0 (O26b's 6,056 plus 13 new cases). A run that refused every outside lookup passed too (before the last 10 cases): it listed the tests that had reached Telegram and NSE. Each fix's new test fails on the old code (checked with HEAD's file swapped in).
- [ ] Rollout with the next PR (owner's go-ahead): engine only; no setting.
- [ ] Owner: Oct 26's 22 censored research trades stay censored unless you want a backfill.
- [ ] Next session: SADHNANIQ should close once in each Smart book.

## October 26 — O26b A far bigger buy still warns on a quiet day; trades stored during the day; warnings scored by a frozen rule (Dev, commit `cf6befc`, pushed, deployed by PR #119 (`3b945eb`, Oct 26))

- [x] On a quiet day, a buy over 1.5x the partner's usual size, or bigger right after a loss, still gets one short size warning (SIZE). It is dropped if the trade is sold before it goes.
- [x] Every trade is stored as it changes (`partner_watch_trips`); `partner_watch_report <day>` lists them with the exact result after charges.
- [x] `partner_watch_score` scores the check's warnings by a rule frozen today. It decides only on days from Oct 27 and gives no verdict before 20 warned trades.
- [x] A restart no longer wipes a closed trade's buy-time facts (found by the new tests, fixed before the commit).
- [x] The flaky "send cut off part way" test is explained (the PLAN's send was sometimes the one that hung) and fixed: it waits for the PLAN first (35/35 runs).
- [x] Tests: partner files 633 passed. Full Dev (Windows venv) engine + scripts suites: 6,056 passed, 4 skipped, exit 0, 12 min 5 s (O26's 6,045 plus 11 new tests); the first full run had the one flaky test (fixed, above).
- [ ] Rollout with the next PR (owner's go-ahead): engine only; the new table creates itself; no setting.

## October 26 — O26 The trade watch tells the day so far once a step of the partner's cash; run figures agree with the warning (Dev, commit `6ec5ce1`, pushed, deployed by PR #119 (`3b945eb`, Oct 26))

- [x] DAY message: each further 10% of the day's cash lost today, once a step, also on a Quiet day. It gives the numbers (result, won and lost, buys soon after a loss, still open, the check to send) and never blocks.
- [x] The check's and the plan's run figure are rounded down: "20%" always comes with the chased-spike warning.
- [x] Tests: watch 112 passed; partner files 622 passed. Full Dev (Windows venv) engine + scripts suites: 6,045 passed, 4 skipped, exit 0, 11 min 50 s (O25N's 6,040 plus the 5 new tests).
- [ ] Rollout with the next PR (owner's go-ahead): engine only, no setting, no migration.
- Evidence behind it (Production, Oct 26, read-only): 21 buys in under three hours, about −₹5,300 after charges (estimated from the watch's looks), Quiet tapped at 09:28, nothing about the day as a whole. Not changed from one day: no threshold, no rule.

## October 25 — O25N O25M's open items closed; promoted to Production (commit `967c2d6`, pushed)

- [x] The brief, wrap, coach note and review prompt are retried only after a send that provably never left (5, 10, 20 min; 4 sends; within 60 min), from the stored text with "Written at". A possible delivery is never resent. New job `partner_daily_retry`.
- [x] A CHECK work-out cut off by a restart is worked out again (row `refreshing` until replaced).
- [x] Env audit (read-only, names and switches only): no orphan or missing names; no `.env` change needed. The real-money switches are still off and the owner halt is still on.
- [x] Tests: Dev (Windows venv) full engine + scripts suites: 6,039 passed, 4 skipped, 1 failed (the calendar-gate guard wanted the new cron's [CALENDAR-GATE] marker; added, then the guard, scheduler, golden and ledger tests: 40 passed). 6,040 = O25M's 6,031 plus 9 new tests. Tests do not show the partner's results or profitability.
- [x] Rollout done 18:45–18:56 IST:
  - PR #118 merged as `f9547c5`;
  - 8 database snapshots `quick_check=ok`, rollback tags `:7468853-20261025`;
  - Production fast-forwarded, built and recreated one service at a time, nginx restarted;
  - `verify_deployment.py` passed; env audit identical except the release SHA;
  - the new jobs are registered; switches off; owner halt on; no order or message.
- [x] Oct 25, 23:02 IST, config only: the owner put a new partner Kite app's `PARTNER_KITE_API_KEY` and
  `PARTNER_KITE_API_SECRET` in Production's root `.env` (`PARTNER_KITE_USER_ID` unchanged).
  - Only `python-engine` reads them, so only it was recreated (`up -d --no-deps --no-build --force-recreate`):
    same image, release `f9547c5`, healthy; no traceback; `/health` reasons unchanged (no_kite_token,
    instrument_cache_unavailable, order_execution_unverified).
  - Checked without printing values: both set, cleanly written, different from the owner's `KITE_API_KEY`, and
    the running engine has them. Zerodha's login page accepts the new key (a session is opened; a made-up key
    gets 400). The secret is proven only by the partner's first login with the new app.
  - The gateway reads only `PARTNER_KITE_USER_ID` (unchanged, matches); no other file holds these values.
  - Owner: the new app's redirect URL must be `<public URL>/api/partner-kite/callback`.
  - No code change, no deploy, no backup (no data change).

## October 25 — O25M R1–R3 fixed in Dev (commit `07e22da`, pushed)

- [x] R1: a CHECK reply is never sent after its prices' 15 s. It is worked out again once for the same option and expiry, else a no-numbers note to ask again.
- [x] R2: quotes need both clocks, zoned and believable. Missing or unreadable is UNVERIFIED, and a future exchange time is INVALID; neither checks a level. A typed price never makes an old quote current; an old future places no level.
- [x] R3: the partner's reminder is retried only after a send that provably never left (5, 10, 20 min; 4 sends; 07:00–08:30) and never after a possible delivery. New job `partner_login_reminder_retry`.
- [x] Tests: Dev (Windows venv) full engine suite 5,744 passed, 4 skipped (617 s) plus scripts/tests 287 passed: 6,031 in all (O25k's 6,015 plus the 16 new tests); focused partner suites 165 passed; the O25L review's four reproductions now fail against this code. Tests do not show the partner's results or profitability.
- [x] (O25N) Rolled out to Production with O25N as `f9547c5` (see the O25N receipt).
- [x] (O25N) The brief, EOD, coach note and review prompt now use the daily-send ledger.

## October 25 — O25L independent release/partner audit

- [x] Production `7468853` image/HTTP identity and Dev source parity verified; normalized hashes match 342 engine/gateway/agent source/config files. VM tunnel active/enabled and source matches Dev. No Production mutation during review.
- [x] Independent focused checks: 490 passed. Four isolated fake-data reproductions confirmed three gaps; they do not represent fixes.
- [x] (O25M) R1: rebuild or expire CHECK market-dependent text at delivery/retry, preserving exact contract identity and bounded/ambiguous delivery handling.
- [x] (O25M) R2: enforce valid quote clocks and current option/future evidence even when an entry price is supplied; label unavailable inputs honestly.
- [x] (O25M) R3: bounded safe retry for provably unsent morning reminders, without globally changing dedup or repeating ambiguous sends.
- [ ] First live partner session: both logins, account reconciliation, persisted message acknowledgement/latency and quote paths; streaming remains off. No unnecessary real trade for testing.
- [ ] Effective-date CAS/session/settlement maintenance before Dec 7; preserve current/replay rules. Subsequent stream and adaptive entry/exit evaluation follow the [review and concrete plan](2026-10-25-independent-production-partner-review.md).
- No source/schema/configuration/deployment change in this audit. Real-money switches remain off; no outbound message/order. Empty qualifications do not by themselves block owner-authorized NOT CHECKED cards.

## October 25 — O25k 07:00 login reminders with each person's own link; per-channel halt set (commit `1d40091`, pushed)

- [x] Production `.env`: OWNER_LIVE_ENTRY_HALT_CHANNELS=momentum,penny,edge. The global halt is still true.
- [x] 07:00 on trading days:
  - the owner gets the Kite login link (skipped if already logged in);
  - the partner gets their own login button, once a day, unless already logged in.
- [x] Tests: engine + scripts full suite 6,015 passed, 4 skipped, exit 0 (11 min 34 s); tests/test_login_reminder.py 5 passed; scheduler surface/census goldens pass with the 07:00 trigger. Not a profitability result.
- [x] Rolled out: PR #117 `7468853`; backup, rebuild, recreate; `verify_deployment.py` passed; reminders at 07:00, halts as set, tunnel answers.

## October 25 — O25j latest docs to Production, rebuild, tunnel settings applied (commit `0cc0edc`; receipt in the plan's O25j slice)

- [x] Real-money check: every engine entry path is off and the owner halt is on, so the engine's new order route can only carry exits.
- [x] Runbook step 9: lift OWNER_LIVE_ENTRY_HALT for F&O only before the Nov 2 run, or nothing buys.
- [x] Done 14:27–14:59 IST:
  - PR #116 merged as `b6b39e8` (`0aa629a` kept);
  - 8 database snapshots `quick_check=ok`, both `.env` backups, rollback image tags;
  - Production fast-forwarded and rebuilt; the tunnel lines added;
  - engine, gateway and agent recreated, nginx restarted;
  - `verify_deployment.py` passed; both services reach Kite through the tunnel;
  - switch false, entry halt true, no order.
- [ ] Owner:
  - the Kite login Monday before 09:15;
  - the weekend steps 1, 3 and 6–9;
  - step 10 after Nov 2.

## October 25 — O25i Oracle ingress complete; direct public tunnel verified

- [x] Owner-added NSG ingress confirmed: stateful TCP 31528, source `0.0.0.0/0`, all source ports. Existing rules retained.
- [x] Direct public negative checks 407/403, and both deployed-image transports HTTP 200 / verified TLS / fake-token rejection. No real broker credential, order or Production volume used.
- [x] Private canonical settings now select the direct endpoint; separate SSH settings/task retained. Receipt stored privately. Production services remain healthy at `0aa629a`, real-money switch off; no Production configuration edit or restart.
- [ ] Operator step 5 adoption, current login/read-only preflight, later funding/explicit order test/activation. Direct route has no SSH-task dependency. Use the updated [single checklist](runbooks/fno-live-test.md); older blocked-port statements below are historical.

## October 25 — O25h SSH bridge ready; Oracle website not needed for tunnel adoption

- [x] Probed the VM's actual cloud authority with official SDK: instance principal authenticated, VNIC read denied (404 `NotAuthorizedOrNotFound`); no cloud change. Removed temporary SDK.
- [x] Installed owner-level Scheduled Task **Trading Sentinel - Kite SSH Bridge**: strict host keys, loopback-only 31528, existing SSH port 22, keepalives, indefinite retries with duplicate instances ignored. Requires owner Windows login; no stored Windows password.
- [x] Actual client and deployed-image transport tests passed; missing-auth 407 / wrong-target 403 / verified TLS HTTP 200. Forced SSH process loss automatically recovered in 58.8 s. Stop/start left Production healthy. No reboot/physical network-loss test or real order.
- [x] Protected `tunnel-client.env` now selects the SSH route; direct endpoint retained separately. Task XML and verification receipt saved privately. No Production `.env` edit; existing application route unchanged.
- [ ] At operator adoption, follow step 5 in the updated live-test checklist and verify login/route. Keep Windows logged in and both SSH/tunnel healthy during trading. No Oracle website step required for this route; account recovery remains useful separately.
- [SSH bridge operation and rollback](runbooks/kite-ssh-bridge.md). This supersedes older statements that cloud 31528 ingress is required before any client adoption.

## October 25 — O25g Production recovered; PR #115 merged and deployed (`0aa629a`)

- [x] Started the three existing services, then verified dashboard/nginx recovery. Reviewed O25f and independently ran 66 focused tests; no new blocking defect found in that review.
- [x] Merged checked PR #115 through GitHub and fast-forwarded Production. Built sequentially and recreated engine, gateway, agent; all healthy, exact merged SHA verified in images/containers/HTTP. Engine log retention 20m x 25 and all application restart policies `always` are effective.
- [x] New Linux engine image: 74 tests passed. New gateway native SQLite/tunnel module checks passed. Protected rollback image tags and eight checked database backups retained outside both repositories.
- [x] Scheduler 88 jobs, partner registration 18, proving-week Oct 26–30 CLI works, evening report enabled. Real-money test false; live bankroll 0. Telegram read-only authentication passes; outbound delivery not tested. No real order sent. No direct Production source/configuration edit.
- [ ] Owner completes Oracle sign-in; permit cloud TCP 31528 and verify its direct TLS path before applying protected client settings. Old 31527 retained.
- [ ] Owner Kite login Monday before 09:15, partner's separate watch login, then observe the proving week's 15:50 reports. Funding/order test/Nov 2–6 activation remain later owner decisions.
- Full [recovery/release receipt](2026-10-25-production-recovery-and-release.md). Earlier stopped/unmerged descriptions below are historical.

## October 25 — O25f review of O25d/O25e: three gaps fixed; Production is down until the owner starts it (commit `e9645de`, Dev, pushed, in draft PR #115, not deployed, switch off)

- [x] Both order routes set: the engine keeps running and real orders are refused (NOT_SENT). It no longer fails at import.
- [x] A malformed run date: buys are refused, and the 09:25 and 15:50 messages still go out, naming it.
- [x] `restart: always` for the engine, gateway and agent. A Docker Desktop update on Oct 25 11:12–11:15 IST left them down.
- [x] The runbook says the tunnel is installed, the `.env` lines are in `tunnel-client.env`, and only the Oracle rule is left. It also adds a "Production running?" check and no updates in market hours.
- [x] Verified on the VM (read-only): `kite-tunnel` active/enabled, listening on 31528, VM firewall ACCEPT. From outside, 31528 does not answer and 31527 does.
- [x] Tests: engine + scripts full suite 6,010 passed, 4 skipped, exit 0 (11 min 36 s); focused suites 140 passed, 1 skipped; the three new regression tests fail on 94a262a/85b464a (checked in a throwaway worktree) and pass now; gateway code unchanged (O25d's receipt: 97 focused passed). Read-only checks: VM kite-tunnel active/enabled, 31528 listening, VM firewall ACCEPT; external 31528 times out, 31527 answers. Not a profitability result.
- [ ] Owner:
  1. `docker start python-engine`, `node-gateway`, `agent` (Production, now);
  2. the Oracle ingress rule for TCP 31528;
  3. PR #115 ready, merged and deployed;
  4. checklist steps 1, 3, 5–9 at the weekend;
  5. step 10 after Nov 2.

## October 25 — O25e VM installation receipt; cloud ingress pending

- [x] Owner's attached Linux USB searched read-only; recovered SSH access, strict saved-host-key match, authenticated expected Mumbai VM. Key and client settings are protected outside the repositories; no private values printed/committed.
- [x] Installed exact O25d source `94a262a`; matching SHA-256, active/enabled service, persisted VM TCP 31528 rule, settings/logs `0600`. Existing 31527 process retained.
- [x] Actual VM self-test **407 / 403 / verified TLS HTTP 200**. Engine and gateway client transports passed against this service through a temporary SSH forward (gateway in disposable Linux image). Fake tokens only; no order calls. Temporary resources closed/removed.
- [ ] Owner finishes Oracle Console sign-in/password recovery; inspect existing security list / NSG and permit 31528, then verify the direct public path. External TCP still times out.
- [ ] GitHub promotion of PR #115, operator client configuration, actual login/preflight and later funding/order test/Nov 2–6 activation. Production remains `582d7a5`, no tracked diff; no application restart or live-trading enablement.
- [ ] Production engine/gateway already stopped at 11:11:48 / 11:11:51 IST (exit 137, OOMKilled false), before this install. Diagnose/restore through the authorized rollout before Monday's messages are expected. Cause not established.
- Full [installation/rollback receipt](2026-10-25-oracle-tunnel-installation.md). This supersedes the older missing-SSH-key statement below; application deployment remains pending.

## October 25 — O25d remediation receipt (Dev code `94a262a`, pushed; VM access pending)

- [x] Documentation identity receipt `ca189f8` pushed; [draft PR #115](https://github.com/urveesh09/trading-sentinel/pull/115) created/attached for normal GitHub promotion. Not merged or deployed; broader S23–O25 branch changes are included.
- [x] All five review comments implemented: frozen authorized entry window/length, no order after failed preflight, conflicting routes rejected before HTTP clients, AMO maintenance excluded, authenticated loopback installer check with external restrictions retained.
- [x] Tests cover delayed startup, immutable dates/length, legacy run migration, zero order calls on failed checks, zero HTTP clients for conflicting routes, maintenance boundaries, restricted-loopback checks, and continued real exits after entries expire.
- [x] Full engine/scripts validation: **6,008 passed, 4 skipped**, exit 0; affected suite **314 passed, 1 existing skip**. Existing warnings and the separately reproduced injected penny-writer teardown diagnostic are documented in the active plan. A restrictive-allow-list real-Kite TLS self-test passed. No claim of deployment or profitability.
- [ ] Existing Oracle VM install/ingress and real client routes: owner confirmed an Oracle account; SSH key/agent and authenticated Console are still unavailable. Owner sign-in is needed; the page is left available. IP-range metadata indicates Mumbai; confirm instance ownership/identity before installation.
- [ ] Later: funds/current Kite login, explicitly authorized broker test order, and owner activation for Nov 2–6. `FNO_LIVE_TEST_ENABLED` stays false; Production is unchanged.
- Historical audit: [independent review](2026-10-25-independent-live-tunnel-review.md). Current implementation and verification: O25d at the top of the active plan and guide. Existing unrelated changes are excluded from implementation commits.

## October 25 — Independent O25b/O25c audit receipt (Dev documentation only)

- [x] Reviewed pushed `d67caad`; independent checks: 116 focused Python tests,
  97 focused gateway tests, and a real local Kite TLS self-test passed.
- [x] Corrected Dev runbook engine commands to use `--user quantuser`, and
  require deployment before invoking a newly shipped module.
- [x] Production inspected read-only: release `582d7a5`, switch false, proxy
  settings unset, no open FNO_LIVE positions/exit intents. Cached login is
  stale; cash is not verified. Old VM port reachable; new port timed out.
- [ ] Before real money: close the run-bound, failed-preflight and conflicting
  route configuration findings; add maintenance and allow-list tests.
- [ ] VM/Oracle installation and actual routes; current login/cash; GitHub
  promotion; explicitly authorized real-order test and later activation.
- Evidence and full remaining work: [review](2026-10-25-independent-live-tunnel-review.md).
  Audit documentation changes are local/uncommitted, not pushed or deployed.
  No strategy/source/configuration change, migration or atlas regeneration.

## October 25 (3) — O25c the owner's dates (proving Oct 26–30, checklist Oct 31–Nov 1, run Nov 2–6), the free encrypted Kite tunnel, a weekend test order (commit `cff5036`, Dev, pushed, not deployed, switch off)

- [x] `scripts/kite_tunnel.py` for the VM:
  - CONNECT to api.kite.trade:443 only, with a password;
  - `install` runs a self-test and prints both .env lines;
  - verified locally against real Kite on Python 3.8, 3.11 and 3.12; unit verified, exposure 1.5.
- [x] Gateway KITE_PROXY_URL: the SDK and the LTP call over TLS inside the tunnel. Verified with the real SDK against Kite.
- [x] Engine:
  - the route is checked to answer (preflight and 09:25), and the password is never printed;
  - a 3-minute market-hours probe of the order route (`📡 KITE ORDER ROUTE DOWN`).
- [x] The test order also runs at a weekend, as an after-market order cancelled before 09:15.
- [x] The runbook is one dated checklist (`docs/runbooks/fno-live-test.md`, steps 0–10).
- [x] Tests: engine + scripts full suite 5,994 passed, 4 skipped, exit 0 (11 min 26 s); gateway full suite 514 passed, 4 skipped, 18 failed only in db.test.js and backlog-reconciliation.test.js (better-sqlite3 cannot load on this Windows Node 24: environment); new tests: test_kite_tunnel.py 10, kite-tunnel.test.js 8, preflight +7, endpoint probe +3, readiness +1 case; live checks: the tunnel and both clients against the real api.kite.trade (Python 3.8/3.11/3.12, the gateway image's Node 20), systemd-analyze verify OK, exposure 1.5. Not a profitability result.
- [ ] Owner:
  - 0. optional: deploy before Mon Oct 26 09:15 (daily proving-week messages, Friday's verdict);
  - 1. the verdict;
  - 2. deploy;
  - 3. cash;
  - 4. the tunnel on the VM and the Oracle ingress rule for 31528;
  - 5. the two .env lines, then recreate both services;
  - 6. login;
  - 7. the read-only preflight;
  - 8. the test order;
  - 9. the switch;
  - 10. retire 31527 after Monday.

## October 25 (2) — O25b the review's nine gaps in the real-money test fixed; bounded runs, readiness, evidence, encrypted route option (commit `abbe073`, Dev, pushed, not deployed, switch off)

- [x] P1:
  - a gateway cleanup failure no longer stops protection;
  - refused price changes are retried, with the broker-confirmed price kept;
  - the exit's identity is written before the send and its order id before any wait, so a restart follows or recovers it by tag;
  - only an MIS holding on the right exchange may be sold;
  - a filled preflight buy is handed to the engine.
- [x] P2:
  - one-lot P&L from fills with one lot's own charges;
  - an UNAVAILABLE verdict when the drawdown halt is unknown;
  - NIFTY enforced in the buy;
  - the runbook order fixed.
- [x] Added:
  - a bounded run (5 sessions, named);
  - the 09:25 readiness message (the preflight runs once);
  - execution evidence in the 15:50 report;
  - KITE_ORDER_PROXY_URL for an encrypted route.
- [x] Tests: engine full suite (Dev, Windows, 10 min 6 s, after the last edit): 5,698 passed, 4 skipped, exit 0. `test_fno_live_test` has 26 tests; 6 reproduce the review's cases (refused modification, restart while the sell waits, lost reply, never-sent tagged exit, NRML holding, non-NIFTY) and failed before the fixes. `test_fno_proving_week` has 8 and `test_fno_live_preflight` 5. Against the previous modules (a scratch copy with `git show HEAD:` of `fno_proving_week.py` and `fno_live_preflight.py`), the one-lot-charges, unavailable-halt and preflight hand-off tests fail as they should. An earlier full run made during editing had one failure: `test_fno_shadow` reads the orchestrator's source by line number while the file was being edited. It passes 18 of 18 alone, and the final run is clean. Gateway: `executor.test.js` 65 passed (+1: a failed hold release keeps the GTT protection). The full gateway suite: 506 passed, 4 skipped, 18 failed in `db.test.js` and `backlog-reconciliation.test.js` (better-sqlite3 native binding unavailable on this Windows Node 24; the files are untouched). No order was placed anywhere. The relay was probed without credentials: plain HTTP answered 200, CONNECT answered 404.
- [ ] Owner:
  1. the verdict;
  2. deploy;
  3. relay: firewall the port to the home IP now, a CONNECT proxy before the run;
  4. the route in the `.env`, recreate the engine, the read-only preflight, the test order;
  5. the switch.

## October 25 — O25 the ₹12,500 real-money F&O test is ready behind one switch (commit `ca12934`, Dev, pushed, not deployed, switch off)

- [x] FNO_LIVE_TEST_ENABLED: one lot of what the paper book buys. NIFTY only, never on an expiry day, one position, own cash, a ₹7,000 floor. Sizing guardrails are relaxed for this test only.
- [x] Real-money gaps fixed before any real order:
  - a live exit left resting at a stale price (now worked down until it fills and followed up);
  - cash holds never released (the next day every buy would have been refused);
  - orders leaving from an unregistered IP (KITE_ORDER_BASE_URL);
  - an open live position unmanaged when switched off;
  - never selling what the broker no longer holds.
- [x] The proving week Oct 26–30 is pre-registered (`fno_proving_week`); a 15:50 owner message each day and the verdict on Fri Oct 30.
- [x] Preflight `python -m fno_live_preflight --test-order`; runbook `docs/runbooks/fno-live-test.md`.
- [x] Tests: engine full suite (Dev, Windows, 9 min 47 s): 5,684 passed, 4 skipped, 1 collection error -- pytest collected `fno_live_test.py` (its name matches `*_test.py`) and ran its helper `test_equity` as a test; renamed `live_equity`. After that, `pytest fno_live_test.py fno_live_preflight.py fno_proving_week.py --collect-only` collects nothing, and the affected files (`test_fno_live_test` 16, `test_fno_proving_week` 6, `test_fno_live_preflight` 3, `test_fno_orchestrator`, `test_fno_hourly_and_scheduler`, `test_performance`) pass 128 of 128. Gateway: `executor.test.js` 64 passed (1 new test, 1 new assertion). The full gateway suite: 505 passed, 4 skipped, 18 failed in `db.test.js` and `backlog-reconciliation.test.js`, which cannot load better-sqlite3's native binding on this Windows Node 24 (an environment limit; the files are untouched). `releaseFilled` was checked against real SQLite in a throwaway container of the gateway image (Node 20, no network). No order was placed anywhere.
- [ ] Deployed: no. Owner, in order:
  1. the verdict;
  2. deploy (engine, then gateway);
  3. ₹12,500 of free cash in the account;
  4. root `.env`: `KITE_ORDER_BASE_URL=http://161.118.160.180:31527`;
  5. the preflight PASS in market hours;
  6. `FNO_LIVE_TEST_ENABLED=true`, then recreate the engine.

## October 24 (night, 4) — O24i the F&O drawdown halt stays and is no longer silent (commit `0b7d7b9`, Dev, pushed, not deployed)

- [x] Decided (the owner delegated it): the 15% drawdown halt stays as it is. Its July – August losses were made by the same entry rule.
- [x] The owner is told once per change of the paper book's size tier or entry halts (`fno_risk_alert`), with the distance to the 15% line. Today: ₹14,298, about six average stop-outs.
- [x] The partner stays in English (no change needed).
- [x] Tests: engine full suite (Dev, Windows, 9 min 32 s): 5,658 passed, 4 skipped, 1 failed — `test_kite_client.py::TestRateLimiter::test_management_priority_is_bounded_and_normal_work_is_fair`, a 10 ms timing test that fails under suite load (`kite_client.py` is untouched; it passed 8 of 8 runs alone, and `test_kite_client` + `test_fno_risk_alert` + `test_fno_orchestrator` together: 66 passed, 1 skipped). `test_fno_risk_alert` 3 passed. Engine only; no client change.
- [ ] Deployed: no. After deploy, expect one owner message: "F&O paper risk: quarter size (0.25x) … ₹14,298 above the 15% halt line".

## October 24 (night, 3) — O24h F&O variants scored on real paths; exit slippage; "check before you buy" (commit `b8cf7a8`, Dev, pushed, not deployed)

- [x] The F&O shadow outcome was a target-hit scenario. The variants are now traded through the live book in the replay (`FNO_SIG_*`).
- [x] Study `fno-entry-t2` (frozen e37504f, scored once): the shipped entry is the best of five. The trend-day continuation is **not supported** and stays off; the variants keep being recorded.
- [x] The 15% drawdown halt cliff is attributed. The live paper book is ₹14,298 above it: an **owner decision**, nothing changed.
- [x] `python -m fno_exit_report`: 7 of 7 level exits since Sep 1 filled past their level (≈ ₹2,235), all before the 10 s fast exit.
- [x] The partner can send "check 22300 pe" for the plan before a buy; WATCH_ON tells them.
- [x] Tests: engine: the full suite 5,656 passed, 4 skipped, exit 0 (573 s); the partner and exit-report files 225 passed with thread and unraisable warnings as errors; study fno-entry-t2 scored once (10 reports) and the halt attribution run. No live broker or Telegram round trip (Saturday).
- [ ] Deployed: no. Ships with S23-O24g (rebuild the engine, then the gateway).
- [ ] Owner: the drawdown halt; the partner's language.

## October 24 (night, 2) — O24g stops moved together told together; "no stop" only from a GTT list read then; the order stream (off) and delivery measurement (commit `797d69b`, Dev, pushed, not deployed)

- [x] Fifth audit: GTTs moved down together were told for one only. Real, fixed. So were two SL orders modified together, and a move under the plan beside another move.
- [x] A "no stop" claim, or a sell-order claim counting a GTT, is made only from a GTT list read in that tick.
- [x] Order stream built, off (`PARTNER_WATCH_STREAM_ENABLED` false). Kite's order updates wake a tick at once; the 5 s reads go on regardless. New dependency `websockets==12.0` (rebuild the image).
- [x] Delivery measurement: `detected_by` per message, tick statistics per day, and `python -m partner_watch_report` (read-only).
- [x] Tests: engine: the full suite 5,648 passed, 4 skipped, exit 0 (576 s), after one test fix (an earlier run: 5,647 passed, 4 skipped, 1 failed, the refused-stream test reading the log through capsys); the watch, stream, partner and scheduler files 244 passed with thread and unraisable warnings as errors. The new tests against db167ed: 7 of the watch file's 95 fail there (the five issues, the wording, the retry). Client unit 65 passed. No live broker, websocket or Telegram round trip (Saturday).
- [ ] Deployed: no. Ships with S23-O24f (rebuild the engine, then the gateway).
  - On the first live day, run `docker exec -u quantuser python-engine python -m partner_watch_report` (read-only).
- [ ] Owner:
  - switch the stream on after the partner's plan has the websocket, and check one live day in the report;
  - pick the next partner features (O24b list).

## October 24 (night) — O24f "none held" only with evidence; sell orders matched by product; a replacement matched to the stop it replaced; the watch says when it cannot see (commit `320fe20`, Dev, pushed, not deployed)

- [x] Fourth audit of the watch: three issues, all real, all fixed. Each is a test that fails on 764055f's watch.
- [x] An orphan sell is "you hold none" only when Zerodha's positions show it. Otherwise the message says it could not check and does not say "cancel it": the order may protect a holding from an earlier day.
- [x] Sell orders are matched by product: an MIS sell on NRML units is told (PRODUCT, never muted).
- [x] A replacement stop is matched to the stop it replaced. Several changed together are told as one change, not paired. A stop cancelled with nothing new is not a move. A GTT modified down is a move.
- [x] A GTT that fired and sold part is told so, not as "no longer active".
- [x] BLIND and BACK, always sent:
  - BLIND: orders unreadable for 60 s; positions for 120 s while the overnight list is unknown; GTTs for 120 s while a holding's protection is unknown;
  - BACK: when that read works again.
- [x] One option held as MIS and NRML is named with the product; units that look converted say so.
- [x] Tests: engine: watch tests 88 passed (thread and unraisable warnings as errors); the six partner test files 204 passed; scheduler closures 26 passed. Full engine suite: 5,629 passed, 4 skipped, 5 errors (593 s). The 5 errors were all in `test_session_phase_golden.py`, at setup: its child Python failed to start (exit 0xC0000142) when Claude Code stopped the run's shell for low memory, and pytest went on to finish. That file then passed alone (7 passed). Client unit 65 passed. No live broker or Telegram round trip (Saturday).
- [ ] Deployed: no. Ships with S23-O24e (rebuild the engine, then the gateway).
  - On the first live days, read:
    - BLIND / BACK in `partner_watch_messages`, and the PRODUCT / ORPHAN counts;
    - `partner_watch_looks` against the 15 s.
- [ ] Owner:
  - streaming next (a websocket dependency, an image rebuild, the paid plan);
  - pick the next partner features (O24b list: pre-buy check and others).

## October 24 (late) — O24e the watch's last races closed; sell orders that could sell short (commit `79629e5`, Dev, pushed, not deployed)

- [x] Third audit of the watch: four gaps, all real, all fixed. Each is a test that fails on ad6190e's watch.
- [x] A message is sent only if the read it was built from is still the latest after the build and after its row is marked; otherwise it is built again (or dropped).
- [x] A plan version and its PLAN / ADDED message go in one transaction; a failed write leaves neither and is tried again on the next tick.
- [x] A moved stop is told for the units that stop sells, the rest said apart, and only while that same order waits there.
- [x] Without a plan stop (no market data, a swing as big as the price), the stop already in place is named; "place it now" is never said over it.
- [x] Freshness: our read ≤ 15 s old, and the exchange's last quote update ≤ 15 s before we received it (was 60 s).
- [x] New loss alarms, never muted:
  - EXCESS: sell orders for more than is held;
  - ORPHAN: sell orders waiting with nothing held.
- [x] The plan no longer tells the partner to raise a lower stop (a comparison only).
- [x] Tests: engine full suite 5620 passed, 4 skipped, exit 0 (9 m 41 s, `winvenv/Scripts/python -m pytest -q`); `tests/test_partner_watch.py` 74 passed (62 before), 60 repeated runs clean after one unreproduced failure (see Remaining); client unit 65 passed (no client change). The new tick tests were run against ad6190e's watch: the four audit gaps and the two new alarms fail there for their reasons; the cut-off-send test passes there too (O24d was already conservative). No live broker or Telegram round trip (Saturday, market closed).
- [ ] Deployed: no. Ships with S23-O24d (rebuild the engine, then the gateway).
  - On the first live days, read:
    - `partner_watch_looks` received_at − quote_at (the 15 s);
    - `partner_watch_messages` outcomes and the EXCESS / ORPHAN counts.
- [ ] Owner:
  - streaming next (a websocket dependency, an image rebuild, the paid plan);
  - pick the next partner features (O24b list: pre-buy check and others).

## October 24 (night) — O24d the watch's advice stays with the partner's position (commit `677c630`, Dev, pushed, not deployed)

- [x] Audit of O24c: seven gaps, all real, all fixed. Each is a test that fails on 2effb5d's watch.
- [x] Stop advice starts from what protects the units:
  - no second SL when a stop already covers them;
  - a tighter stop is never widened;
  - a part covered gets an SL for the rest only.
- [x] Outbox: each message is built just before it is sent, from the latest book read.
  - A plan for a trade already closed, or a warning no longer true, is `superseded`, not sent.
  - A provably unsent message survives a restart and is sent rebuilt.
- [x] Keys per trade and incident. A later trade in the same option, or a carried position the next day, gets its own warnings.
  - What covered a trade is remembered across a restart.
- [x] One reconciled count (Zerodha's when it differs) for every message and plan version. What was bought and sold is said apart.
- [x] Levels are instructions only against a fresh price (STALE / UNCHECKED: a reference to check). Selling now is priced against the bids' sizes.
- [x] Tick budget: reads and waits share 4 s; optional reads wait a tick; sending goes beside the tick.
- [x] Review: an off-card trade with the partner's own SL is not said to have "no written stop".
- [x] Tests: engine full suite 5608 passed, 4 skipped, exit 0 (9 m 35 s, `winvenv/Scripts/python -m pytest -q`); `tests/test_partner_watch.py` 62 passed (45 before); the partner and backstop test files 240 passed; client unit 65 passed (no client change). The 13 new tick tests were run against 2effb5d's watch: 12 fail for the audit's reasons, the lifecycle test only on the new cover line. No live broker or Telegram round trip (Saturday, market closed).
- [ ] Deployed: no. Ships with S23-O24c (rebuild the engine, then the gateway).
  - On the first live day, read `partner_watch_messages`:
    - the outcomes (acknowledged / superseded / expired / muted);
    - detected_at − event_at and sent_at − detected_at.
- [ ] Owner: streaming once the partner's paid plan is active (a new websocket dependency, an image rebuild, a live check). Pick the next partner features (O24b list).

## October 24 (evening) — O24c the trade watch made trustworthy; a fired backstop recognised; a stable usual size (commit `7d0cb6f`, Dev, pushed, not deployed)

- [x] Audit A-G on 08a95e3 reproduced and fixed.
  - Each reproduction is a test that the old code fails.
  - Before/after probe: A1 130 → 65 held, A2 0 → 65, B "protected" → ABSENT, D "place SL at ₹90" (price ₹20) → "already under the plan stop", F fired backstop found.
- [x] Held: from each fill (GET /trades), per product, a carried position from its overnight quantity, confirmed by Zerodha's positions. A difference uses Zerodha's count, and the message says so.
- [x] Cover: FULL / PARTIAL / ABSENT / UNKNOWN with units, same product only.
  - A fired stop that has not sold → UNFILLED after 10 s.
  - An unreadable GTT list says nothing and is read again.
- [x] Delivery: a provably unsent message (no connection / 429 / 5xx) is sent again, rebuilt; a timeout is not. Event, detection and Telegram-ack times are stored.
- [x] Levels: checked against the price just read; a crossed plan stop is never offered as a stop. Futures levels are named as futures.
- [x] Plans: version 1 immutable; a restart reloads it; a new buy order adds a version and an ADDED message.
- [x] Timing: book reads ≤ 4 s each; the plan runs beside the tick (≤ 1.5 s wait, 25 s deadline).
- [x] Backstop: a fired SL listed as LIMIT with its trigger is recognised.
- [x] Review: the usual size starts from the 45 days before the window; "Rules of 24 Oct 2026" on the page and the PDF.
- [x] Tests: engine full suite 5590 passed, 4 skipped, exit 0 (9 m 31 s, on the final code; an earlier run before the last test: 5589 passed); tests/test_partner_watch.py 45 passed; client unit tests 65 passed; Vite build passed. Before/after probe on 08a95e3 vs the working tree: A1 130 → 65 held, A2 0 → 65, B 'protected' → ABSENT, D 'Place the SL order now: trigger ₹90' (price ₹20) → 'already under the plan stop', F fired backstop False → True. No live broker or Telegram round trip (market closed).
- [ ] Deployed: no. Ships with S23-O24b (rebuild the engine, then the gateway).
  - After deploy, on the first live day, read `partner_watch_messages`: detected_at − event_at, sent_at − detected_at, the outcomes and the PARTIAL count.
- [ ] Owner: streaming once the partner's ₹500 plan is active (new websocket dependency, image rebuild, live check).

## October 24 (afternoon) — O24b partner size vs their habit; system on the 15:40 F&O close (commit `3c6523e`, Dev, pushed, not deployed)

- [x] O24-SZ: no fixed tenth of cash anywhere for the partner.
  - UNUSUAL_SIZE flags more than 1.5 times their usual share; the usual is the median of the last 20 trades, once there are 5.
  - The rule is "Usual size".
  - The watch warns only on a much-bigger-than-usual buy.
- [x] O24-MC2: the F&O session facts are at 15:40:
  - time to expiry, the hedge gamma hours, futures candles (job at 15:45), the analytics gate, the expiry-book capital close;
  - the ops, health and telemetry windows.
  - Cash stays at 15:30, and strategy times are unchanged.
- [x] Tests: engine full suite 5560 passed, 4 skipped, 1 failed (winvenv, Python 3.11.9, 9 min 23 s): the failure was tests/test_oct21_audit_fixes.py's weekday session length, which is now 09:15-15:40 (23,100 s); that test was updated and passes, together with tests/test_partner_insights.py (53 passed). After the run only those two test expectations changed, not code. The modules moved to 15:40 have their tests passing: 346 in the targeted run, then 43 after the updates. The watch 20, insights 34 and PDF 13 tests pass. The Oct 23 review rebuilt on a copy of Production's partner tables gives Usual size 12/12 and score 43/72. The route golden changes only research_future_candles (15:40 -> 15:45)
- [ ] Deployed: no. Ships with O24 (rebuild the engine).
  - After deploy: Oct 23's review shows "Usual size 12/12".
  - `research_future_candles` runs at 15:45.
- [ ] Owner: decide whether any strategy time should move with the close (FNO hard flat 15:10, entries end 14:45, the expiry book's BL late 15:30).

## October 24 — O24 partner: stops as Zerodha shows them, 15:40 close, plain refusals, trade watch (commit `53280d9`, Dev, pushed, not deployed)

- [x] O24-SR the review reads every stop:
  - fired stops (LIMIT/MARKET with a trigger);
  - stops turned into a sale (CONVERTED, from the history);
  - placement times from the history;
  - older days rebuilt from trigger changes;
  - a sale that cannot be told says nothing.
- [x] O24-RF Zerodha's refusals in plain words: margin for a buy, and a sale counted as a new short sale (another sell waiting, more than held, or the products differ).
- [x] O24-MC the partner modules close at 15:40 (`market_calendar.DERIVATIVES_CLOSE_TIME`); the evening wrap moves to 15:50.
- [x] O24-PW the trade watch (`partner_watch.py`), messages only:
  - a 09:00 login button, then "watch on";
  - every 5 s: PLAN, NO_STOP, LOWERED (first, then under the plan or off the buy price), REMOVED, REFUSED, CLOSE;
  - "Quiet today" keeps only LOWERED, REMOVED and REFUSED;
  - a reconnect button after a lost login;
  - shadow looks every 15 s;
  - "Assistant: …" lines in the review.
- [x] Tests: engine full suite 5559 passed, 4 skipped, exit 0 (winvenv, Python 3.11.9, 9 min 29 s); an earlier full run had one timing flake in tests/test_kite_client.py (the rate-limiter fairness test, untouched code), which passed 3 of 3 alone; partner tests 224 passed (new tests/test_partner_stop_reading.py 15 and tests/test_partner_watch.py 19); client unit tests 64 passed and the Vite build passes; a server render of the page shows the assistant line, the plain refusal and the lesson; the Oct 23 review rebuilt with Dev code on a copy of Production's partner tables (read-only export) gives the numbers above; the route goldens add exactly partner_watch_tick and partner_watch_prompt and move partner_eod_wrap and partner_hedge_eod_summary from 15:40 to 15:50
- [ ] Deployed: no.
  - Rebuild the engine, then the gateway.
  - First trading day after deploy:
    - 09:00 login button;
    - after the login, "Trade watch on until 15:40";
    - a PLAN message within about 10 s of a buy;
    - `partner_watch_message kind=… delivered=True` lines;
    - `partner_watch_messages` rows;
    - the review's Oct 23 shows "Moved the stop down · 9 times".
- [ ] The paid Kite plan on the partner's key: no code change needed.
  - If Zerodha issues a new API key or secret, the owner updates the root `.env` and restarts the engine.
  - Log `partner_watch_partner_market_data_unavailable` means the key has no market data, and the owner's quotes are used.
- [ ] Owner decisions open:
  - the system-wide 15:40 close (time to expiry, EOD and attribution times, analytics gates);
  - when to score the shadow exit plans;
  - whether the "more than a tenth of your cash" line should use another share.

## October 23 (evening) — O23 partner review: earlier days, PDF, rule meanings (commit `66cfb7c`, Dev, pushed, not deployed)

- [x] O23-PH earlier days:
  - a day bar steps back and forward and lists 120 days;
  - Progress days open their review;
  - an earlier day reads "that day", and tomorrow's focus shows on the newest day only;
  - Progress stays the last 30 days whichever day is open.
- [x] O23-PD "Download PDF": the open day's review as `trading-review-YYYY-MM-DD.pdf` (engine reportlab + DejaVu; gateway passes only a PDF, 20 a minute, session needed).
- [x] O23-PM every rule says what it means. "Traded a card" = the trade was on a card the system sent on Telegram that day (the same option, bought after the card arrived).
- [x] Tests: engine full suite 5524 passed, 4 skipped, exit 0 (winvenv, Python 3.11.9, 9 min 12 s); the new tests/test_partner_review_pdf.py 12 passed; in the engine image (Debian 13, Python 3.11.17, fonts-dejavu-core, pinned packages) the partner tests 111 passed and the default font path embeds DejaVu with every symbol covered; gateway jest in a throwaway container 522 passed, 4 skipped (40/41 suites, partner-kite 10); client unit tests 63 passed and the Vite build passes; the real Oct 23 review printed to an 11-page PDF in 0.25 s and was checked page by page; the route golden adds exactly the two new GET routes
- [ ] Deployed: no.
  - The engine image needs a rebuild (reportlab, pillow, charset-normalizer, fonts-dejavu-core); then the gateway.
  - After deploy:
    - open `/?view=review` and step to Oct 19;
    - download Oct 23's PDF;
    - in the engine, `python -c "import partner_review_pdf as p; print(p.fonts())"` names `ReviewSans-…` with `embedded=True`.
- [ ] Check on the partner's phone that the download works from the Telegram link; if the in-app browser blocks it, decide whether to add "Send the PDF to my Telegram".

## October 23 — S23 Oct 23 audit fixes (commit `7e2a2b9`, Dev, pushed, not deployed)

- [x] S23-BS1 (P1, live only): a lost backstop receipt is resolved by the order's own tag, quantity, exchange and time, never by shape; doubt holds the exit and pages. The audit's reproducer now proceeds instead of adopting the old stop.
- [x] S23-COST1: one rule for equity charges. CNC sold the session it was bought pays intraday charges; held overnight it pays the full delivery schedule (tracker, EDGE confirmed exit, Momentum closes). DCMSRIND would be ₹48.84, not ₹82.58 (and not the audit's ₹118.31).
- [x] S23-G1: entry gates price full costs (the ₹50k bypass is gone); Momentum acceptance unchanged.
- [x] S23-SG: engine `stop_grace_period: 45s`, uvicorn graceful wait 10 s.
- [x] S23-R1: second Momentum terminal pass at 16:05 for trades still censored.
- [x] S23-U1: ETF iNAV tickers left out of the universe screen.
- [x] S23-H1: gateway health degrades on recent dead letters, recent unsynced orders and any unsynced order that may have filled; older settled backlog is under `stale_backlog`.
- [x] S23-T1: every scheduler run has its id before its marker; completions are written with the growing budgets and replay without duplicates.
- [x] S23-M1/M2: nudge quotes the last measured refresh; 16:00 digest has an all-books block (main, Smart V1, overnight with holdings, subtotal; V2 apart).
- [x] S23-S1: overnight trades record displayed bid/ask and the exit-quote bid; the comparison shows `realism` counterfactuals. S23-Q1: short quote batches name the missing symbols.
- [x] S23-D1: PR #112/#113 slices now say deployed.
- [ ] Oct 6 Momentum allocation holdout is due; evaluate it at `b03afa5` (its fingerprint commit, since S23 changed `engine.py`).
- [x] Tests: engine 5512 passed, 4 skipped (full suite, exit 0); gateway 519 passed, 4 skipped (full jest suite in a throwaway Linux container from the gateway image, no network); the health, dead-letter and backlog suites re-run after comment edits: 19 passed.
- [ ] Deployed: no. After deploy, see the plan's rollout list (clean shutdown receipt, 16:05 retry line, smaller history scope, health `ok` with `stale_backlog`, nudge, digest block, overnight `realism`).
- [ ] Owner decisions pending: old backlog clean-up via the reviewed reconciliation; whether anything about the ₹127.79 historical over-charge is reported beyond the docs (the ledger is not rewritten).

## October 22 (evening) — T22-BG / T22-U (commit `3a9f674`, Dev, pushed, deployed 2026-10-22 19:38 IST by PR #114 (`582d7a5`))

- [x] Suite hang at exit diagnosed: a leaked aiosqlite worker from an unheld startup catch-up. Not caused by A22; A22 itself passed in full (5,451).
- [x] Fourteen fire-and-forget sites are held via `background_tasks.spawn` (ledger write, post-login init, catch-ups, alerts); failures are logged; shutdown drains.
- [x] Tests can no longer hang: per-test drain plus a session-end connection guard.
- [x] `aiosqlite` pinned 0.20.0 → 0.21.0: 0.20 leaked a worker when a connect was cancelled mid-open (proven by a test that fails on 0.20.0). The engine image must be rebuilt to pick it up.
- [x] Universe refresh reads history only for quoted in-band EQ symbols; universe identical over 40 randomised sets; Production estimate 10,235 → ~956 reads.
- [x] Tests: engine 5460 passed, 4 skipped (full suite, Windows winvenv, aiosqlite 0.21.0; exit 0, no leaked worker); client unchanged (60 passed, vite build ok).
- [x] Deployed 2026-10-22 19:38 IST (PR #114, `582d7a5`). Images were built one service at a time (a combined build was stopped for low host memory). `verify_deployment.py` passed for the engine, gateway and agent; the engine image has aiosqlite 0.21.0; no `Task was destroyed` or errors on start; `/health` shows the release and `fno_exit_paths` (recording, 0). `trading_ready=false` is the standing `order_execution_unverified` (no real broker order yet).
- [ ] Next session (2026-10-23): `penny_universe_refresh_done elapsed` in minutes, `penny_universe_history_scope fetch≈900–1,000`, `count=100`, quality audit like today's.
- [x] (done in S23-SG) Engine stop grace: SIGKILL came 3 s after SIGTERM at this redeploy (exit 137, `cause=unclean_stop`); see the plan.

## October 22 — A22 audit follow-up (commit `ffa979c`, Dev, pushed, deployed 2026-10-22 19:38 IST by PR #114 (`582d7a5`))

- [x] P1 broker backstop: intent before send, an unreadable ledger holds the exit, uncertain sends reconciled from the order book (live only).
- [x] P2 Momentum terminal pass: history fetched with no write lock held; one short transaction per ticker.
- [x] P2 exit-path recorder: bounded queue, one guarded writer thread, per-session cap, drops counted (ops `fno_exit_paths`), drained on shutdown; settings bound on each line.
- [x] P2 exit-arm evaluator: scores only bound, same-contract, gap-free evidence whose CURRENT reproduces the live exit; mismatches listed.
- [x] P2 partner login: one 35 s deadline; deeper read and coach note in the background; the review shows progress.
- [x] P2 coaching extrema: whole minutes inside the holding only; buy/sale-minute prices shown apart as uncertain.
- [x] Enrichments: Smart V1/V2 `versus` (opportunities, stop-outs, missed winners, fees, hold, rupee-hours); scope labels; version separation verified.
- [x] Tests: engine 5451 passed, 4 skipped (full suite, Windows winvenv); client 60 node tests passed, vite build ok; gateway partner-kite jest 7 passed.
- [x] Deployed 2026-10-22 19:38 IST (PR #114); `/health` has the `fno_exit_paths` counters.
- [ ] Still to see on live use: `params` on the first exit-path line of an F&O position, the partner login status line, `versus` in `/experiments/penny-smart`.

## October 21 (night, 3) — SX-F1 / SX-P2 owner-delegated calls (commit `ace52ab`, Dev, pushed, deployed: merged by PR #113 (`33065ed`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] F&O profit lock needs a second look ≥ 8 s after the first under its floor (rollback `FNO_PROFIT_LOCK_CONFIRM_SEC=0`).
- [x] Every F&O exit look recorded (`fno_exit_paths`), exported, and replayable by arm (`fno_exit_cadence.py`).
- [x] PEN_SMART_V2 (wider noise-aware stop, three-close thesis failure) runs beside unchanged V1; `GET /experiments/penny-smart`.
- [x] Partner cards and expiry promotions: no change, with the reasons in SYSTEM_GUIDE.
- [x] Tests: new 14; full engine suite 5,433 passed, 4 skipped, 0 failed (9 min).
- [ ] Deployed: no. After deploy: exit-path lines on the first F&O position; two Smart state rows after the first Penny scan.
## October 21 (night, 2) — SX-M1 Momentum shadow scoring (commit `27ee87b`, Dev, pushed, deployed: merged by PR #113 (`33065ed`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] Gap-exit closes shown apart and never scored; promotion gate counts scored closes. Related tests 58 pass; full suite not rerun.
- [ ] SX-F1 F&O live-cadence exit evidence: designed only (see NEXT_AGENT_PLAN).
## October 21 (night) — O21-PX partner's deeper review (commit `68eec28`, Dev, branch `codex/production-correction-hedge-p0`, pushed, deployed: merged by PR #113 (`33065ed`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] One review link every trading day after the brief
  (`ensure_review_message`: the coach note's button, else the prompt).
- [x] Partner's Zerodha read adds order history (numeric id GET), positions
  and equity margins, best effort; new tables `partner_orders`,
  `partner_order_changes`, `partner_broker_positions`,
  `partner_account_days`.
- [x] Traded options' 1-minute candles from the owner's market data (prints
  fallback), `partner_trade_paths`; gateway login wait 45 s.
- [x] Round trips split (re-entries are their own trades); ENTRY_UNDER_STOP;
  new lessons CHASED_SPIKE, GAVE_BACK_PROFIT, STOP_LOWERED,
  PRICE_RAISED_TO_FILL, BIG_RISK, HELD_OVERNIGHT, INSUFFICIENT_FUNDS;
  positives CUT_LOSS_SAVED, STOP_TRAILED.
- [x] Review: rules kept, per-trade chart and "what the option did", day
  numbers, orders, window statistics with plain lines, tomorrow's focus.
- [x] Tests: `tests/test_partner_insights.py` 31 pass; partner suites 120
  pass; full engine suite 5,417 passed, 4 skipped, 0 failed (9 min 24 s); client `node --test` 59 pass;
  `npx vite build` OK; gateway partner jest 10 pass.
- [ ] Deployed: no. Merge the branch, rebuild engine and gateway (no new
  setting; the partner's keys as already listed).
- [ ] After deploy: the 15:40 link; after the partner's login the
  `partner_paths_stored` line and charts on the review.
## October 21 (late) — Oct 21 audit fixes + overnight forward shadows (commit `462d28f`, Dev, branch `codex/oct21-audit-fixes`, pushed, deployed: merged by PR #112 (`046f3ff`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] S21-R1 15:32 terminal pass for virtual Momentum trades (receipts
  CLOSED / CENSORED); S21-R2 RS identity binds index, daily bars, rules,
  pool; S21-R3 replay runtime arm admits like the runtime; S21-E1 EDGE
  entry-day event check; S21-L1 restart overlap on trading sessions.
- [x] R21-M1 EDGE rows carry real outcomes, ranking is not a gate, alarm
  wording; R21-M2 hourly allocation and equity; heartbeat slot on
  delivery; T21-X transport kinds.
- [x] O21-ON shadows `ON_TWO_LARGER` and `ON_TIGHT_SPREAD` on the overnight
  book (declared 2026-10-21 from the book's own cost split; research only,
  own cash) and `GET /experiments/edge-overnight`.
- [x] Docs drift: the Oct 19 fix tests are 15 (collected), not 17.
- [x] Tests: new `tests/test_oct21_audit_fixes.py` 18 pass;
  `tests/test_oct15_audit_fixes.py` updated (transport kinds); related
  suites 223 pass; goldens regenerated (one route, one job); full engine
  suite 5,386 passed, 4 skipped, 0 failed (9 min 2 s); `scripts/tests` 276 pass.
- [x] Evidence used (read-only, Production engine container): the overnight
  store's 16 split exits (close→open +₹986.97, entry spread −₹462.11,
  15:20→close −₹108.41, charges ₹677.78 over 20 closes, net −₹991.05).
- [ ] Deployed: no. Merge order: `codex/production-correction-hedge-p0`,
  `codex/partner-coach-standard-capital`, then this branch (it contains
  both); rebuild the engine.
- [ ] After deploy: `momentum_shadow_terminal` at 15:32 with closed/censored
  counts; shadow rows at the 15:20 overnight entry; the 15:45 EDGE alarm
  quiet when the paper leg enters, or naming the real refusal.

## October 21 (night) — the partner's review page + explained lessons (commit `6f882f0`, Dev, branch `codex/partner-coach-standard-capital`, pushed, deployed: merged by PR #112 (`046f3ff`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] O21-PL each flag: what happened, why it matters (this trade's
  numbers), the better action and what it would have paid, the rule;
  impact = actual − better, same order count; a profitable rule-break is
  still a lesson.
- [x] Stop discipline from Zerodha (SL orders + GTTs, GET `/gtt/triggers`
  read-only): no stop, stop wider than the card, stop cancelled; only on
  complete days with the GTT list read.
- [x] `partner_lessons.py`: the day review (lesson of the day with the same
  trade's other mistakes folded in, what went well, trade stories, cards not
  taken, data notes), progress (this week against last, clean streak), the
  evening note.
- [x] Partner dashboard `PartnerReview.jsx` (Today / Progress / All
  details); Zerodha login lands on it; owner "Partner's view" button.
- [x] Tests: `tests/test_partner_coach.py` rewritten (21, every figure
  recomputed), new `tests/test_partner_lessons.py` 10,
  `tests/test_partner_broker_sync.py` 32; with
  `tests/test_partner_fill_capture.py` 89 pass; golden regenerated (one
  route); full engine suite 5,368 passed, 4 skipped, 0 failed (9 min 1 s). Gateway
  `tests/integration/partner-kite.test.js` 7 pass; full jest 498 pass, 18 fail in `tests/unit/db.test.js` and `tests/unit/backlog-reconciliation.test.js` (better-sqlite3 has no native binary on this Windows host; environment, as before).
  Client `node --test tests/*.test.mjs` 56 pass (new
  `tests/partnerReview.test.mjs` 4); `vite build` ok; the page was
  server-rendered with a real `/partner/review` payload (no runtime error).
- [x] Environment: Windows `python-engine/winvenv` (pytest 8.0.0); no
  browser in this session (render checked server-side, not on screen).
- [ ] Deployed: no. Same order as below.
- [ ] First Zerodha evening: open the review on a phone; check the lesson
  against the partner's Kite order book.

## October 21 (evening) — the partner's Zerodha fills + coach-only review page (commit `9648f95`, Dev, branch `codex/partner-coach-standard-capital`, pushed, deployed: merged by PR #112 (`046f3ff`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] O21-PK `partner_broker_sync.py`: evening "Open today's review" button
  (Kite login for the partner's own Personal app); the callback reads GET
  `/orders` + `/trades` only, refuses any account but
  `PARTNER_KITE_USER_ID`, token in memory until 06:00; one ZERODHA report
  per filled option order, matched to cards; `partner_broker_days`.
- [x] Coach: Zerodha fills replace taps on read days; NOT_TRADED after a
  complete read; the note waits for the read and says "(from Zerodha)".
  Card buttons off while Zerodha is configured.
- [x] Gateway `/api/partner-kite/callback` + `/coach`: coach-only session
  (`partner_view`, never `authenticated`); client "Your trading review".
- [x] Owner `/api/auth/callback` refuses the partner's account (or every
  account but `ZERODHA_USER_ID`). It never checked the account before.
- [x] Tests: new `tests/test_partner_broker_sync.py` 28; with
  `tests/test_partner_coach.py` and `tests/test_partner_fill_capture.py`
  63 pass; golden regenerated (3 route additions); full engine suite
  5,341 passed, 4 skipped, 0 failed (9 min 12 s; collected before the 28th Zerodha test, which passes on its own). Gateway: new `tests/integration/partner-kite.test.js` 6 and
  `tests/unit/auth-account-guard.test.js` 3 pass;
  full jest 497 pass, 18 fail in `tests/unit/db.test.js` and `tests/unit/backlog-reconciliation.test.js` (better-sqlite3 has no native binary on this Windows host; environment, as in the afternoon receipt). Client: `node --test tests/*.test.mjs` 52 pass;
  `vite build` ok.
- [x] Environment: Windows `python-engine/winvenv` (pytest 8.0.0); Kite
  behaviour from Zerodha's docs (Personal plan: order and portfolio APIs, no
  market data; static IP for order endpoints only; token expiry 06:00), not
  yet exercised against the partner's account.
- [ ] Deployed: no. Same order as below (expiry-v3 first, then this branch).
- [ ] Setup: the owner creates a separate app in their developer account
  with the partner's client ID (redirect
  `https://<NGROK_URL>/api/partner-kite/callback`; Personal if offered). The owner
  adds `PARTNER_KITE_API_KEY`, `PARTNER_KITE_API_SECRET` and
  `PARTNER_KITE_USER_ID` to the root `.env`, and `PARTNER_KITE_USER_ID`
  (plus their own `ZERODHA_USER_ID`) to `node-gateway/.env`. Then restart
  the engine and gateway.
- [ ] First evening: the prompt arrives after 15:40; the login lands on the
  review; `partner_zerodha_synced` count matches the partner's order book.

## October 21 (afternoon) — partner fill capture + coach, standard capital, F&O broker backstop (commit `b580af2`, Dev, branch `codex/partner-coach-standard-capital`, pushed, deployed: merged by PR #112 (`046f3ff`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] O21-PC cards carry Bought/Skipped buttons, exit updates Sold; replies
  record or correct prices; off-card "b NIFTY 22950 PE 120 x2"; only the
  partner chat is read; card text and gates unchanged.
- [x] Partner Coach page + `GET /partner/coach`: did vs card plan, flags with
  reasons and rupee effect, manual reaction allowance 120 s; evening note
  only on days with reported trades; card price paths frozen at the wrap.
- [x] O21-SC Standard Capital page + `GET /performance/standard-capital`:
  every book on one capital (₹10k / ₹12.5k / ₹2L / ₹5L / custom), `since`
  for the current version; read-only, paper, not a forecast.
- [x] O21-BS live F&O entries rest a broker SL backstop; exits cancel and
  read it first; paper never places one.
- [x] Tests: new `tests/test_partner_fill_capture.py` 26,
  `tests/test_partner_coach.py` 9, `tests/test_standard_capital.py` 8,
  `tests/test_fno_broker_backstop.py` 17; goldens regenerated (additions
  only); full engine suite 5,314 passed, 4 skipped, 0 failed (9 min 15 s). Clean baseline at `561ae70` in a
  scratch worktree: 5,254 passed, 4 skipped (9 min 8 s). Gateway: new
  `tests/integration/partner-coach-proxy.test.js` 4 pass; full jest 488
  pass, 18 fail in `tests/unit/db.test.js` and
  `tests/unit/backlog-reconciliation.test.js` (better-sqlite3 has no native
  binary on this Windows host: "Could not locate the bindings file";
  environment, not code). Client: `node --test` 51 pass; `vite build` ok.
- [x] `tests/test_mark_to_market.py` clock race fixed: one fixed instant per
  module (a quote stamped after `now` had a negative age and read STALE);
  46/46 three runs in a row. The Oct 19 receipt's 5,527 vs Oct 21's 5,253:
  the Oct 19 run also included `scripts/tests` (276 tests, all pass today);
  no engine test disappeared.
- [x] Environment: tests ran with `python-engine/winvenv` (Windows, pytest
  8.0.0); the Production trial ran read-only inside the engine container
  (`-u quantuser`, SQLite `mode=ro`).
- [ ] Deployed: no. Merge `codex/production-correction-hedge-p0` first
  (expiry-v3, before Thursday's SENSEX expiry), then this branch; rebuild
  engine and gateway outside 12:59–15:40 on an expiry day.
- [ ] After deploy: `partner_cron_registered jobs=16`; no getUpdates 409;
  tell the partner about the buttons (only without Zerodha; with it the
  evening "Open today's review" button replaces them, O21-PK above).

## October 21 — expiry-v3 (B takes BP's pair target) and expiry-shadow-v5 (commit `a88da98`, Dev, pushed, deployed: merged by PR #112 (`046f3ff`), running in Production at `582d7a5` (Oct 23 audit attestation))

- [x] B (main) sells both legs once the pair nets 20% after fees (BP's rule).
  BP was never worse than B on any expiry B traded (+₹2,998.74 over four;
  Oct 19 forward +₹722.46).
- [x] BL (shadow) = v2's per-leg B on the same strangle; BP retired, its
  history still prints. BR is BL plus its leg stop.
- [x] CI (new shadow) = C sold once the index is back inside the box
  (in-sample +₹2,429.99 against C); AE tested and not added (−₹167.32).
- [x] A, C, D, budgets, execution and the owner's 10-expiry rule unchanged.
- [x] Oct 19 audit fixes: X-1 settled legs labelled worthless/intrinsic (the
  15:38 sale does fill ITM legs); X-2 still-index counts and RV to 15:15; X-3
  rule-version split in tallies and paired lines; X-4 strangle leg lines name
  the open partner; X-5 failed-break index and line printed.
- [x] Replay of Production Oct 6/8/13/15/19 through Dev: only B (= old BP), BL
  (= old B) and the new CI rows change; main book in-sample +₹8,755.33 (v2
  +₹5,756.59), still 4 losing expiries of 5. In-sample, not evidence of
  profit.
- [x] Tests: `tests/test_expiry_paper.py` 63 pass; full engine suite
  5,253 pass, 4 skip, 1 fail (8 min 40 s). The failure, `test_mark_to_market.py::TestEquityMark::test_zero_shares_position_is_flat`, is a clock race in that test (its quote is stamped after `now`, so the age is negative and reads STALE); it does not touch the expiry module, passes alone, and a different test of the same file failed the same way in an earlier run.
- [ ] Deployed: no (merge, rebuild the engine before the SENSEX expiry on
  Thursday Oct 22, outside the 12:59–15:40 window).

## October 19 — Oct 19 audit fixes (commit `d12bb1d`, Dev, pushed, deployed by PR #111)

- [x] O19-E1 EDGE morning scan scores the last completed session (`before_date`).
- [x] O19-P1 partner update gap per card (45 s), reminder outside the daily cap.
- [x] O19-P2 unsendable QUEUED cards → `EXPIRED_UNSENT`.
- [x] O19-S1/S2 Smart held names quoted in the scan batch; halt reasons named;
  hashed Smart policy files untouched.
- [x] O19-O1 overnight pick ≤ free cash / open slots (replay mirrors it).
- [x] O19-F1 `FNO_LOCK_LATE_ARM` / `FNO_LOCK_LOOSE_KEEP` / `FNO_LOCK_OFF` replay arms.
- [x] O19-M2 `MOM_RS_PULLBACK` shadow + replay variant + `momentum-pullback` job.
- [x] O19-B1 bootstrap order; O19-M1 hourly silent-scan heartbeat.
- [x] Tests: full suite 5,527 passed, 4 skipped (9 min 23 s); new tests/test_oct19_audit_fixes.py 15 (collected; recorded as 17 until Oct 21)
- [x] Deployed by PR #111 (merge `2fc12ee`, Oct 20 22:56 IST; engine image built 22:59 IST; the
  running container has the `before_date` scan fix, checked Oct 21). Was: no.

## October 18 — simulation-report fixes (commit `a0a3fd8`, Dev, pushed, merged by PR #111)

- [x] O18-F1 F&O replay dated expiry calendar; `CURRENT` arm; exporter
  `option_expiries`.
- [x] O18-P1 classic Penny PENNY_PAPER exits fill like the runtime paper
  executor (lifecycle v5; `REFERENCE` for old receipts).
- [x] O18-E1 `EDGE_OVERNIGHT_RUNTIME` replay arm; runtime realism refusal
  split without behaviour change.
- [x] O18-R1..R3 runner: EDGE/Swing/Range lifecycle jobs, bounded daily tail,
  entry-dated windows, `penny-smart`, current Momentum contract + index.
- [x] No strategy threshold, runtime config or schema changed.
- [x] Tests: full suite `pytest tests ../scripts/tests` 5,512 passed, 4 skipped, 0 failed (9 min 10 s); new tests/test_oct18_sim_fidelity.py 8, runner tests 20.
- [ ] Deployed: not needed for the engine (research tooling); merge to keep
  Production's `scripts/` in step.

## October 15 — expiry-v2 (C takes CX's failed-break exit) and expiry-shadow-v4 (commit `5458d2d`, Dev, pushed, deployed by PR #110)

- [x] C (main) sells its ticket on A's failed break. CX's rule was never worse
  than C on any of the 4 expiries (Oct 15 forward +₹2,018.54).
- [x] CH (shadow) = v1's held C on the same entry; CX retired, its history
  still prints.
- [x] A, B, budgets, execution, context and the owner's 10-expiry rule are
  unchanged. AL, BP and BR are not promoted (AL worse; BP/BR no forward
  entry).
- [x] Summary: per-window fresh-index counts (B 0 of 9 on Oct 15); paired
  lines matched per entry; context "window" labels; each day's own rules in
  the header.
- [x] Replay of Production Oct 6/8/13/15 through Dev: only C's rows change,
  exactly to CX's results; main book in-sample +₹7,836.98 (v1 +₹4,648.34),
  still 3 losing expiries of 4. In-sample, not evidence of profit.
- [x] Tests: `tests/test_expiry_paper.py` 60 pass; full engine suite
  5,228 pass, 4 skip, 0 fail (8 min 7 s, on the shared working tree with a6d820d).
- [ ] Deployed: no (merge, rebuild the engine before the next expiry).

## October 15 (evening) — Oct 15 audit fixes (commit `a6d820d`, Dev, pushed, deployed by PR #110)

- [x] O15-N1 no-answer provider calls counted by kind; outages paged at
  start and end through the acknowledged outbox (≥ 120 s market overlap,
  ≥ 5 failures).
- [x] O15-H1 historical sends gated at send time (3 per 1.05 s).
- [x] O15-M1 partner sends that never connected retry within their
  validity; ambiguous failures stay manual.
- [x] O15-R1 a restart with a held/unknown book pages from 60 s; EDGE token
  wait bounded in elapsed time.
- [x] O15-B2 stop samples carry their time (stale ⇒ "no price seen near the
  stop"); wrap paths end at the 15:15 exit.
- [x] O15-D1 deployed status recorded for PR #107/#108/#109 entries below.
- [x] O15-D2 late overnight notices dated in the sent text.
- [x] Tests: new `tests/test_oct15_audit_fixes.py` 28 pass; full engine suite 5,168 pass, 4 skip, 0 fail (5 min 22 s), `tests/test_expiry_paper.py` excluded because the expiry agent's uncommitted work is in the shared tree.
- [ ] Deployed: no (merge, rebuild the engine).

## October 15 — expiry-shadow-v3 and expiry-audit diagnostics (commit `db6e028`, Dev, pushed, deployed by PR #109)

- [x] CX: C plus a sale on A's failed break; same entry as C, one ticket a
  day.
- [x] BR: B plus a 50% per-leg premium stop; same strangle as B.
- [x] Summary: mark denominators with unmarked-leg reasons, context field
  availability, the paired shadow − primary line, and per-play rupees in the
  owner tally.
- [x] Primary `expiry-v1`, `expiry-exec-v2`, Telegram trade lines and the
  owner rule are unchanged.
- [x] Replay of Production Oct 6/8/13 packets through Dev: 0 row mismatches;
  diagnostics equal the audit's independent counts. In-sample only, not
  evidence of profit.
- [x] Tests: `tests/test_expiry_paper.py` 57 pass; full engine suite
  5,197 pass, 4 skip, 0 fail (8 min 22 s, on the shared working tree).
- [x] Deployed by PR #109 (merge `4e5836e`, Oct 15 07:39 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild the engine). Scoring starts at the first
  expiry after deploy.

## October 15 — second review R1/R2 (commit `934aa2c`, Dev, pushed, deployed by PR #109)

- [x] R1: EDGE cutoff checked before every candidate admission; an accepted
  fill is kept.
- [x] R2: outbox changes are row-scoped; a page queued mid-send survives
  and is delivered.
- [x] Tests: full engine suite 5,188 pass, 4 skip, 2 fail, 1 known flake deselected (7 min 56 s). Both failures are in `test_expiry_paper.py` and come from the expiry agent's uncommitted shadow-v3 work in progress (with the committed `expiry_paper.py` a v3 test fails instead). None touch R1/R2 code. `test_oct13_audit_fixes.py` 49 pass; EDGE suites pass.
- [x] Deployed by PR #109 (merge `4e5836e`, Oct 15 07:39 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild the engine).

## October 15 — review F1–F5 of the Oct 13 fixes (commit `ec1d5a2`, Dev, pushed, deployed by PR #109)

- [x] F1 EDGE catch-up re-checks the 15:15 cutoff after the token wait; the
  scan re-checks it at the entry boundary.
- [x] F2 only a COMPLETED EDGE scan writes the atomic daily receipt; the
  cron and catch-up share one lock.
- [x] F3 the wrap carries the stop time separately from first-event
  scoring.
- [x] F4 the restart page counts every book (unknown is not zero) and is
  delivered through an acknowledged, backed-off, deduplicated outbox.
- [x] F5 the hourly Penny fill is joined by execution-attempt identity;
  otherwise "fill n/a". Checked against Production's Oct 13 UNITEDPOLY rows
  (read-only).
- [x] Tests: full engine suite 5,187 pass, 4 skip, 0 fail (7 min 45 s; known mark-to-market flake deselected); `test_oct13_audit_fixes.py` 46 pass. Expiry code untouched.
- [x] Deployed by PR #109 (merge `4e5836e`, Oct 15 07:39 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild the engine).

## October 13 — Oct 13 audit fixes (commit `433a81a`, Dev, pushed, deployed by PR #109)

- [x] O13-B1: a stop closes the buyer idea (`CLOSED_INVALIDATED`); no later
  target, reminder or authorizer pass; the stop itself still sends;
  pre-change rows close on the next pass.
- [x] O13-B1/B4 wrap: the held premium path ends at the stop, then "after
  exit (not held)"; no event reads "no level seen (5-min samples)".
- [x] Buyer fallback is a one-option card (`BUYER_VIEW_FALLBACK_V1`), never
  the SELL-leg spread card.
- [x] O13-B2: failed pulses keep the delivered cap; 5-minute retry; 12
  failures a day at most.
- [x] O13-B3: SENSEX option fees on BFO for exit, admission reserve, fee
  reserve, buyer loss at SL, protection card and shadow. Ledger history
  unchanged.
- [x] O13-Q1: `before_send` gate on every quote attempt; admission waits for
  the last send. O13-Q2: cancelled or failed dispatcher releases queued
  callers.
- [x] O13-R1: `lifecycle_events.jsonl` with host_suspend, thread_stall,
  clean_shutdown and startup receipts; operator page on a market-hours gap
  with open positions.
- [x] Penny: Avg R from the position row ("n/a" if unknown); hourly report
  shows the fill price; paper exit provenance fields.
- [x] Liquidity filter: unlisted names drop in one line.
- [x] EDGE startup catch-up waits for the token (10 min max) and skips a day
  whose scan already completed.
- [x] Tests: full engine suite 5,174 pass, 4 skip, 0 fail (7 min 44 s; known mark-to-market flake deselected); `test_oct13_audit_fixes.py` 33 pass. Expiry code untouched.
- [x] Deployed by PR #109 (merge `4e5836e`, Oct 15 07:39 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild the engine).
- [ ] After deploy: no `TARGET_ZONE` or reminder after an `INVALIDATION` for
  the same idea; quote `over_documented_limit` 0; one
  `lifecycle_startup_receipt` line at boot.

## October 12 (night) — O12-PB2 card numbers verified (commit `feed23e`, Dev, pushed, deployed by PR #108)

- [x] Index conversion vs real SENSEX index (Oct 8): median +0.4, mean |16| points.
- [x] Premium model on 41,950 pairs; 60-minute decay; target range 0.85–1.0.
- [x] Loss at SL from the buy limit plus spread and charges; exact stop price; near-stop flag.
- [x] Five real Oct 6–9 cards replayed: levels correct; the premium stop protected every loss.
- [x] Tests: full engine suite 5,141 pass, 4 skip, 0 fail (7 min 24 s); partner, hedge and identity suites 231 pass.
- [x] Deployed by PR #108 (merge `4fd45f3`, Oct 12 21:45 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild the engine).

## October 12 (evening) — O12-PB partner messages for an option buyer (commit `304ad70`, Dev, pushed, deployed by PR #108)

- [x] Buyer card (about 300 characters vs 1,670): one option, buy-up-to limit,
  skip time, stop and target on the index plus option premium, risk per lot,
  exit time. Dispatch label and identity unchanged.
- [x] One-line updates (exit / book + SL to cost / square off); a malformed
  view falls back to the old wording.
- [x] Brief and wrap for NIFTY/SENSEX in two lines each; the wrap shows each
  card's option premium path.
- [x] OI flow pulse: one message per index per new fact, 30-minute gap,
  6 a day; crisis-only regime notice; own-book caution notice off.
- [x] Tests: full engine suite 5,139 pass, 4 skip, 0 fail (7 min 22 s).
  `test_partner_buyer.py` 14; orchestrator buyer tests 5; partner, hedge,
  qualification, policy identity, scheduler and goldens: 681 pass.
  Agent and gateway untouched.
- [x] Checked against Production (read-only): Oct 6–12 card and update
  lengths; Oct 9 22550 CE premium path (₹97 at the card, ₹125 at the target
  time, ₹141 peak).
- [ ] After deploy, first session: read the `partner_msg` log lines; check
  the card's `≈` index levels against the real index; count pulses.
- [x] Deployed by PR #108 (merge `4fd45f3`, Oct 12 21:45 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild the engine). Rollback
  `PARTNER_BUYER_MESSAGES=false`.

## October 12 — Oct 12 audit fixes (commit `d4a75fc`, Dev, pushed, deployed by PR #108)

- [x] O12-F1 flat fast exit off the lock and out of telemetry; regular tick waits for a fast pass.
- [x] O12-R1 anchored chain (1 request), DR/fired-signal reads in the management lane, per-stage read timing.
- [x] O12-Q1/Q2 shared → quote bucket → send; post-wait batch lane; bounded fairness; cancel-safe; keyed 500 chunks.
- [x] O12-C1/C2 truncated dump retried; usable-only no-op; stale symbols dropped; snapshot clocks validated.
- [x] O12-T1/T2/T3 tilt identity pairing, frozen manifest, open/unavailable, drawdown, hourly offload.
- [x] O12-S1 Smart exit-date total on `/health`; rec 10 overnight ladder receipt; O12-D1 wording.
- [x] Engine suite (all files): 5,118 pass, 4 skip, 2 fail. Both pass when
  re-run:
  - `test_kite_client_methods::test_methods_go_through_rate_limiter`, an
    `inspect.getsource` test: `kite_client.py` was edited during the run.
    Files a–k re-run in order: 2,399 pass.
  - `test_mark_to_market::TestFnoMark::test_actual_fno_writer_qty_is_not_multiplied_twice`,
    the known order/date-dependent mark test; it passes alone.

  `test_oct12_audit_fixes.py`: 25 pass. Quote/lanes/Oct 9 files: 53 pass.
  F&O, chain users, scheduler and goldens: 293 + 88 pass. Agent and gateway
  untouched.
- [x] Tilt checked on a read-only copy of Production F&O rows: same 22
  pairs and nets; drawdown added.
- [x] Deployed by PR #108 (merge `4fd45f3`, Oct 12 21:45 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild the engine).

## October 9 (night) — F&O shadow FNO_SPREAD_TILT_V1 (commit `2d658b8`, Dev, pushed, deployed by PR #107)

- [x] Shadow module, hourly report line, `/ops/fno-spread-tilt`; 4 tests.
- [x] Checked read-only on Production data (reconciles to the F&O ledger).
- [x] F&O/routes/ops/surface tests: 607 pass.
- [x] Deployed by PR #107 (merge `df55f80`, Oct 11 23:47 IST; recorded Oct 15 from the Production audit). Was: no.

## October 9 (evening) — open items closed (commit `68e965a`, Dev, pushed, deployed by PR #107)

- [x] F&O fast exit ON by default (10 s management only).
- [x] Gateway notify 64 KB body; best-effort alerts split into parts.
- [x] Ledger/position gaps explained (receipt doc); no ledger rows changed.
- [x] Smart prior-day positions exit at the first executable bid (existing book rule + symbol quotes).
- [x] Engine suite (all files): 5,090 pass, 4 skip, 1 fail —
  `test_mark_to_market::TestFnoDrMark::test_all_legs_fresh` in the full run
  only; it passes 3/3 alone with these changes (known order/date-dependent,
  see the Oct 4 slice). Gateway jest: 484 pass, 18 fail in `db.test.js` /
  `backlog-reconciliation.test.js` (the same pre-existing Windows baseline);
  the new split/limit/notify tests pass.
- [x] Deployed by PR #107 (merge `df55f80`, Oct 11 23:47 IST; recorded Oct 15 from the Production audit). Was: no (merge, rebuild engine + gateway).

## October 9 — Production audit fixes (commit `959392a`, Dev, pushed, deployed by PR #107)

- [x] O9-R1 symbol cache snapshot + 2-min recovery job + `/health` + watchdog.
- [x] O9-S1 Smart held exits quoted by symbol; `smart_penny` on `/health`.
- [x] O9-M1 Momentum skips on unusable cache; heartbeat bounded; non-2xx logged.
- [x] O9-O1 overnight symbol fallback; DATA_UNAVAILABLE receipt after the last retry.
- [x] O9-Q1/Q2/Q3 dispatch gate, instrument-path status counting, 500-key chunks.
- [x] O9-E1 expiry outbox on `notice_outbox`; UTF-16 part lengths.
- [x] Engine suite (expiry file run separately): 5,039 pass, 4 skip, 1 fail —
  `test_s5_provider_lanes::test_without_bulk_waiters_ordering_is_unchanged_from_s2`,
  a 200/s timing test on the unchanged `RateLimiter`; it passed 6/6 re-runs
  alone (load flake). `test_expiry_paper.py`: 51 pass. `test_oct9_audit_fixes.py`: 14 pass.
- [x] Oct 8 expiry replay (925 packets) re-run on this code: identical trades,
  summary parts 3,472 + 826.
- [x] Deployed by PR #107 (merge `df55f80`, Oct 11 23:47 IST; recorded Oct 15 from the Production audit). Was: no (owner merges `codex/production-correction-hedge-p0` and rebuilds the engine).

## October 8 (late night, 2) — follow-up review F1–F3 (commit `1f4321b`, Dev, pushed, not deployed)

- [x] F1 overnight decision clock, cutoff recheck, actual entry time, snapshot TTL.
- [x] F2 gateway 422 for rejected content; `notice_outbox` classification; overnight outbox.
- [x] F3 quote budget enforced with merged batches; counters complete; 429 counted.
- [ ] Expiry outbox adopts `notice_outbox` (expiry agent).
- [x] Engine suite: 5,075 pass, 4 skip, 0 fail. Agent: 390 pass. Gateway jest:
  478 pass, 18 fail in `db.test.js` / `backlog-reconciliation.test.js`, the
  same 18 failing on the unchanged baseline (pre-existing on this Windows host);
  the notify tests (10) pass. Expiry test durations are unchanged by the budget.

## October 8 (late night) — independent review R2–R6 (commit `fc58da3`, Dev, pushed, not deployed)

- [x] R2 research arms explicit; re-run reproduces −₹5,267 / +₹6,968.
- [x] R3 overnight `visible-asks-v2` (re-quote, 30-min last trade, re-walk).
- [x] Overnight outbox parts and step-over (expiry R1 flaw).
- [x] R4 cohort unavailable attribution.
- [x] R5 agent guard release.
- [x] R6 endpoint budget measurement and `/ops/provider-budget`.
- [x] Full engine suite: 5,064 pass, 1 fail (`test_surface_matches_golden`,
  the intended new `/ops/provider-budget` route); golden regenerated with
  `TS_UPDATE_GOLDEN=1`, that file then 4 pass. Agent suite: 390 pass.

## October 8 (night) — review R1: expiry notices split; refused row stepped over

- [x] `notice_parts` (3,500-character parts, at line ends, nothing dropped)
  and per-part outbox rows.
- [x] `flush_notices` steps over a row refused 3 times; it stays pending, and
  two failures in a row stop the flush.
- [x] `test_expiry_paper.py`: 49 pass (3 new).
- [x] Oct 8 replay (read-only copy of the Production store): summary in 2
  parts, 3,472 + 826 characters.
- [ ] Owner: merge and rebuild before October 13. On that day, confirm the
  summary parts arrived on Telegram.

## October 8 (night) — Oct 8 production audit fixes (commit `7f028ed`, Dev, pushed, not deployed)

- [x] O8-F1 peak persistence without futures (`update_best_premium`).
- [x] O8-F2 bought-put sign; `FNO_TIME_STOP_RESPECTS_PREMIUM=False` from replay.
- [x] O8-O1 overnight `visible-asks-v1` entry fill contract.
- [x] O8-P1 scorecard "observed" wording, 30-date window.
- [x] T6 Momentum cohort report outside the frozen fingerprint; freeze verifies.
- [x] O8-A1 agent status publish timeout/overlap/streak.
- [x] Equal-open wording corrected in guide and code comment.
- [x] Full engine suite (`winvenv python -m pytest tests`): 5,054 pass, 4 skip,
  0 fail (process hangs at exit after the summary, known host issue).
  Agent suite: 389 pass.
- [x] Replays: `docs/research/fno/2026-10-08-time-stop-sign/` (18 archived sessions).
- [ ] Merge, rebuild, then verify the first F&O single-leg and overnight entry receipts.

## October 8 (evening) — owner's expiry stop rule

- [x] Rule recorded in the design doc header, the guide and the plan.
- [x] `owner_rule_lines` added to every expiry day summary.
- [x] Test `test_the_owner_stop_rule_is_tallied_in_every_summary`.
  `test_expiry_paper.py`: 46 pass.
- [x] Checked on a read-only copy of the Production store: expiry 2 of 10, lost 2 of 2.
- [ ] At expiry 10: report the verdict and the per-play drop recommendations.

## October 8 — first SENSEX expiry audit follow-up (`expiry-shadow-v2`, `expiry-context-v1.1`)

Commit `b7d3f4d` on `codex/production-correction-hedge-p0` (docs-identity
follow-up recorded below it). Status: Dev, pushed, not deployed.

- [x] T5: 966 slots; no tick at exactly 15:40 (tick and scheduler guards).
- [x] T4: OI context reads fresh quotes only and records `oi_fresh`/`oi_window`.
- [x] The summary shows each snapshot's nominal and actual read time, and a
  whole-trade path line per entry.
- [x] The expiry quote batch waits in the limiter's management lane (rate unchanged).
- [x] New frozen shadows AL and BP; A/B/C thresholds unchanged.
- [x] Tests: `test_expiry_paper.py` 45 pass (7 new).
- [x] Expiry plus scheduler/cron tests: 133 pass.
- [x] Full Python suite (`.\winvenv\Scripts\python.exe -m pytest tests`):
  5,043 pass, 4 skip, 0 fail. The process hung at exit after the summary,
  which is a known host issue.
- [x] Replay of the retained Oct 8 Production packets: a read-only `docker cp`
  of `/data/cache.db.expiry-paper.db` into the scratchpad, run through Dev.
  All A/B/C/BH/C500/D legs and the audit's path marks matched to the paise.
  AL +₹501.63 and BP +₹786.76 are in-sample only.
- [x] Atlas regenerated. No schema, config or migration change. No
  Production edit.
- [ ] Owner: merge and rebuild before the next expiry (Tuesday Oct 13, NIFTY).
- [ ] After that expiry: check that the summary shows 966 slots, OI coverage,
  AL/BP rows, and a lower max decision lag.

## October 7 (evening) — F&O profit lock + re-entry gate; audit T1–T3

- [x] `tests/test_fno_profit_lock_and_reentry.py` (9 tests):
  - lock arming, the half-gain floor, no arm-and-fire on one sample,
    precedence and the no-futures path;
  - the re-entry level and margin, the Oct 7 case blocked and the other
    direction allowed;
  - plan refusal, the levels SQL and `best_premium` persistence.
- [x] `test_edge_overnight_paper.py`: 19 pass, adding:
  - the PRAENG-like same-session retry;
  - LTP retry after the grace and the stop at 15:20;
  - a missed whole session gets no split;
  - `prior_session` skips holidays.
- [x] `test_expiry_paper.py`: 38 pass, including the ±20% D stress, which
  records a breach and is not capped.
- [x] F&O replay grid saved in `docs/research/fno/2026-10-07-exit-and-reentry/`.
- [x] `test_momentum_shadow_integration.py`: 9 pass. The selective entry
  keeps a strong stock in a rising market. It refuses on a falling market,
  low relative strength or a missing index, and the same scan with the gate
  off accepts.
- [x] The 4 long-standing suite failures are fixed (76 pass):
  - `mark_to_market` DR: the code could not read the contract-bound leg
    format that `fno_dr_book` has stored since `9e26e1b` (every real spread
    was UNSUPPORTED), and it subtracted `net_premium_rs` on top of
    per-leg (mark − entry) P&L. Both are fixed. No runtime caller passes DR
    rows (`main.py` uses `fno_dr_rows=[]`), so no live value was wrong.
  - `proactive_demo`: the fixed Sep 1–7 2026 dates aged out of the 30-day
    report window on Oct 1, which broke the 3 demo tests. The demo now
    anchors to a recent week and takes its five sessions from the same NSE
    calendar rule the diagnostic uses (Oct 2 is a holiday).
- [x] Full suite before the overnight guards: 5,030 passed, 4 skipped,
  0 failed (395 s).
- [x] Overnight realistic-entry guards: `test_edge_overnight_paper.py` has 21
  passing tests. They cover every refusal reason, and that a refused pick is
  replaced by the next ranked one (the scan is ranked 10 deep).
- [x] Partner re-entry gate: `test_partner_manual_advisory.py` covers the
  Oct 7 case. 439 tests matching partner, hedge or advisory pass.
- [x] Partner context: 460 partner/hedge/advisory/brief/EOD tests pass,
  including the dormant-hedge decoupling and the EOD card scorecard.
- [ ] Oct 8: the partner receives the 09:50 brief and the 15:40 EOD with
  the card scorecard, and intraday analytics stay silent.
- [ ] Oct 8+: a `reentry_not_confirmed` partner attempt appears only after a
  same-day invalidation in that direction.
- [ ] Oct 8+: the overnight ENTRY `skipped` list shows the realism reasons.
  After 30+ trades, compare the live entry cost with the 25 bps assumption.
  If real slippage is 0.5% or more, the edge is gone; stop the book.
- [ ] Oct 8+: the Momentum funnel shows `selective_*` refusals, and paper
  entries only on up-market days. After 30+ overnight exits, count
  `open_is_prev_close` and compare net with and without those exits.
- [ ] After the rebuild:
  - check the first `profit_lock` or `reentry_not_confirmed` rows in
    `fno_positions` and `fno_signals`;
  - check that any overnight `EXIT_RETRY_*` notice arrives with its reason;
  - on Oct 8 SENSEX, check that the summary has no `RESERVE BREACH` unless
    the move exceeded 5%.
- [ ] After 20 forward F&O single-leg trades, compare against the replay
  baseline. If the lock or the gate costs money forward, set the flags off;
  no code change is needed.

## October 7 — expiry chain context (`expiry-context-v1`, record-only)

Commit: see `git log`, on `codex/production-correction-hedge-p0`.

- [x] Every expiry tick records the ATM straddle and the IV it implies,
  realized volatility so far, OI walls, max pain, PCR, OI change per side,
  and the future's build-up. Every leg records its OI.
- [x] Snapshots are taken in each A/C signal, at 14:30 and at 15:13:30. The
  summary shows them and how the close met them.
- [x] No rule reads the context. A whole day gives identical positions with
  and without OI.
- [x] `test_expiry_paper.py`: 36 pass (4 new, including a context failure that
  still records the tick). Cost and EDGE overnight
  tests pass. Full suite: 5,006 pass, 4 skip, 4 fail (dev_acceptance_harness,
  integrated_dev_demo, mark_to_market DR, proactive_intelligence; all in the
  earlier no-change failure list).
- [x] Pushed; not deployed.
- [ ] Owner rebuilds the engine before October 8 (the first observation).
- [ ] After the expiries, the owner decides which context becomes a frozen
  gate or label.

## October 6 (night) — overnight entry/overnight attribution

- [x] `test_edge_overnight_paper.py`: 15 pass, including the split and the
  delayed exit (which records no split).
- [ ] After rebuild: the first 09:17 message shows the two parts for each
  trade.
- [ ] After 10+ sessions: sum `entry_vs_close_rs` and `overnight_rs`
  separately. Only then consider an entry-clock study, frozen first.

## October 6 (night) — Penny durable brake (C3) and allocation freeze

- [x] `tests/test_penny_daily_brake.py` (3 tests):
  - today's paper partial and close legs trip the brake, and other days,
    books and deposits are excluded;
  - a restart rebuilds the same value;
  - an unreadable ledger blocks live and keeps paper.
- [x] Penny integration and scanner tests: 34 pass. Main-surface and add_job
  goldens: 4 pass.
- [x] Allocation manifest frozen (experiment
  `momentum-allocation-holdout-from-2026-10-07`).
- [ ] After about 10 sessions with capital skips, run `evaluate` on a
  read-only Production DB copy and record holdout per policy, net and
  drawdown, without changing the runtime.

## October 6 (night) — research writer bounded wait (R1)

- [x] `test_research_archive.py`: 19 pass. A 0.3 s holder delays an append
  instead of dropping it, and a holder past the bound is named in the
  refusal. Research, partner and scheduler isolation tests: 211 pass.
- [ ] After rebuild: count `research_storage_stop` and
  `partner_research_input_capture_failed` (Oct 6: 7 and 4). If any remain,
  the `holder=` field names the culprit.

## October 6 (night) — overnight buy charges and partner management retry

- [x] O1: `test_edge_overnight_paper.py`, 13 pass. Includes the Oct 6
  reproduction (reserved Rs 28.93, cash −Rs 7.59 rebuilt), the buy-side and DP
  split, and a cash-bound admission that fits premium plus charges.
- [x] A1: `test_partner_manual_advisory.py` covers a 50 s old target update
  sent after one refused send, an EXPIRED_UNSENT reason past 360 s, and
  acknowledged-claim reconciliation.
- [x] Partner, hedge and overnight suites: 427 pass. Repaired existing tests:
  - the qualification fixture clock expired on Oct 6 (29-day validity from
    Sept 7);
  - the delivery-blocker tests now pin the qualified-only contract
    (`SEND_UNQUALIFIED=False`).
- [ ] After rebuild: the old Oct 6 TARGET_ZONE row closes on the first scan
  as `EXPIRED_UNSENT` (`idea_retired_session_end`). It is not sent.
- [ ] After rebuild: the overnight entry message's `cash_after` is ≥ 0.

## October 6 (evening) — expiry shadow plays (`expiry-shadow-v1`)

Commit `6c2a82f` on `codex/production-correction-hedge-p0`: pushed, not deployed.

- [x] BH (B held, no bank or trail), C500 (C inside ₹500) and D (short iron
  condor, 2 → 1 → 0 steps out, held to settlement) run beside A, B and C. They
  send no Telegram trade lines and have their own summary section.
- [x] D's maximum loss is (gap − credit) × qty + entry charges + STT reserve,
  and must fit ₹2,500. If quotes are lost, D is valued at that maximum.
- [x] Dropped the A fee-filter variant: it could never trade inside ₹2,500.
- [x] `test_expiry_paper.py`: 32 pass (4 new shadow tests).
- [x] Full suite: 4,983 pass, 4 skip, 11 fail (the same 11 that fail without
  these changes; see the section below).
- [ ] Owner rebuilds the engine before October 8; the shadow plays are scored
  after 20 expiries.
- [ ] D stays paper only; selling options needs margin, the owner's decision.

## October 6 — expiry first-day audit remediation (`expiry-exec-v2`)

Commit `db5153d` on `codex/production-correction-hedge-p0`: pushed, not deployed. Production runs `70a2256`.

- [x] Decision clock after quote receipt; start and decision times and limiter
  timing on each tick.
- [x] Full five-level depth and index/future status logged; refusal counters.
- [x] `bank_pending` keeps a partial bank's remainder (survives restart).
- [x] Serialised outbox flush (expiry and EDGE overnight); `sent_at` is the
  acknowledgement time; separate `expiry_paper_flush` job.
- [x] A dark-index expiry is recorded (day, ticks, summary).
- [x] BSE options charge (`FNO_BSE_EXCHANGE_TXN_PCT=0.000325`); schedule
  frozen per position.
- [x] Sell and summary messages show fees, filled net, assumed and whole
  modeled.
- [x] Unchanged: strategy thresholds, ceilings, freshness limits, paper-only.
- [x] Tests (`.\winvenv\Scripts\python.exe -m pytest`):
  - `test_expiry_paper.py`: 28 pass (corrected on October 6 evening; an
    earlier note said 29). Eight are new: the clock probe, window crossing,
    partial bank across a restart, concurrent flush, dark-index day, BFO fee
    freeze, v1 store migration, and the mixed-contract label.
  - Focused expiry, EDGE overnight, cost, golden, scheduler and cron-gating
    tests pass.
  - Full suite: 4,978 pass, 4 skip, 12 fail.
    - 11 of the failures are in the dev-acceptance, integrated-demo,
      mark-to-market DR, partner delivery/advisory, proactive and
      qualification tests. They fail identically with these changes stashed.
    - The 12th, `test_penny_cron_gating`, was this change: the new flush job
      had no `is_trading_day` gate. The gate was added and the test passes.
- [x] Environment limit: on this host, pytest sometimes hangs at interpreter
  exit after all tests report, with and without these changes (3 of 4
  baseline runs). Run with `timeout` and read the summary line.

## October 5 (late night) — expiry book second review

Commit `263dd48` on `codex/production-correction-hedge-p0`: pushed to Dev, not deployed.

- [x] Exit-fee reserve: buy charged once, one sell-order fee per lot reserved.
- [x] `require_delivery` on `/api/internal/notify`, 502 on refusal, used by the
  paper outboxes.
- [x] Settlement labelled as our sampled index; filled and assumed totals on
  separate lines.
- [x] Python: `test_expiry_paper.py` 20 pass; focused expiry, EDGE overnight,
  cost, scheduler and golden selection 134 pass (`.\winvenv\Scripts\python.exe
  -m pytest ...`).
- [x] Gateway: new `internal-notify-ack.test.js` (3) and the `sendAlertOnce`
  case in `alert-dead-letter.test.js` pass. Full jest: 476 pass, 4 skip, 18
  fail; all 18 are in `db.test.js` and `backlog-reconciliation.test.js` and
  fail identically with these changes stashed (native SQLite on this host).
- [x] Full Python suite not rerun for this change.
- [ ] Owner merges and rebuilds both containers (Production runs `acc7181`).

## October 5 (night) — expiry-day book review fixes

- [x] Hard loss ceiling (premium plus charges); A tries ATM, else one strike
  OTM.
- [x] Fresh, depth-walked fills; latched exits; `AUCTION_WINDOW` labels.
- [x] Futures-confirmed breakout with no stale carry-over.
- [x] `reconcile` settles leftovers as assumed or unresolved (hourly job plus
  every tick).
- [x] Durable Telegram outbox.
- [x] Tests: `tests/test_expiry_paper.py` 19 pass. They cover gaps,
  bank-then-gap, one-lot banking, stale and one-unit quotes, missing bids,
  outage settlement, the outbox, and the second-trade ceiling. Goldens were
  updated.
- [x] Full suite: 4,967 pass, 4 skip, 8 fail. None of the failures is in the
  expiry book:
  - `test_partner_delivery_blockers` ×3 already fail at `653560a`;
  - `test_mark_to_market::test_all_legs_fresh` is clock-dependent and passes
    alone;
  - the rest are the known pre-existing failures.
- [ ] Owner merges and rebuilds Production (running `acc7181`).

## October 5 (night) — scheduler telemetry and Penny funnel stages

- [x] `scheduler_telemetry.py`: retried final write, failure log, parked
  replay, and the `inflight_state` split. `test_scheduler_telemetry.py` and the
  H2 tiers tests: 33 pass. The new tests fault-inject a locked database at
  completion.
- [x] `ops_metrics.py`: `stages_json`. `test_ops_metrics.py`: 28 pass,
  including a reconciliation of the Oct 5 shape (2 accept rows, 1 admitted,
  1 not admitted, 1 fill) and a column migration.
- [ ] After rebuild, check `/ops` `funnel[].stages` for the first trading day,
  and check for no `scheduler_telemetry_completion_write_failed` lines or for
  replays.

## October 5 (night) — partner advisory labels

- [x] Unqualified cards are delivered as "PURE ADVICE — NOT CHECKED", qualified
  ones as "PURE ADVICE" (`config.py`, `partner_manual_advisory.py`,
  `hedge_advisory.py`).
- [x] Partner, hedge and qualification-boundary tests: 132 pass. New tests
  cover the label, the authorizer under flag on/off, and the qualified label.
- [ ] After rebuild, confirm the partner's first labelled card (at most 2 per
  day).

## October 5 (night) — Momentum auto-execute

- [x] `node-gateway/server/config.js`: `MOMENTUM_AUTO_EXECUTE` defaults to `true`.
- [x] Production `.env`: `OWNER_LIVE_ENTRY_HALT=true` (verified by key-only grep).
- [x] Gateway `momentum-auto-execute` and `momentum-execution` tests pass.
- [ ] Owner lifts the halt when real automatic Momentum buys are wanted.

## October 5 (night) — EDGE overnight C5/C6

- [x] Notice outbox plus restart catch-up (`edge_overnight_paper.py`,
  `scheduler_setup.py`).
- [x] `test_edge_overnight_paper.py`: 9 pass (outbox retry and send-once; late
  exit at LTP; exit within grace at the open; entry only before the close).
  Scheduler goldens updated with `TS_UPDATE_GOLDEN=1` (one new job); scheduler
  and surface tests pass.

## October 5 (night) — audit remediation slice 3

- [x] C8 whole-trade analytics; Swing heads-up typed signal; heatmap log names;
  DP ₹15.34.
- [x] Tests:
  - `test_performance_analytics.py`: 9 pass, including the new partial-leg
    case.
  - `test_main_breadth_integration.py`: 3 pass; the new heads-up test fails
    without the fix.
  - `test_edge_portfolio_replay.py`: 12 pass; the DP assertion is updated to
    about 1.75%.
- [ ] Deferred: C2 BSE option exchange rate (0.0325% vs NSE 0.03553%, about
  ₹3.6 per ₹1 lakh premium; many call sites plus the entry cost snapshot); C4
  one DP per scrip per day for partial EDGE sells.

## October 5 (night) — Penny paper profit lock

- [x] `penny_profit_lock.py`, monitor wiring in `main.py`, flag
  `PENNY_PROFIT_LOCK_ENABLED=True` (paper MIS only).
- [x] Tests: `tests/test_penny_profit_lock.py` (rule, SUTLEJTEX Oct 5 path,
  monitor raise→bank, target exit, missing quote, flag off) plus
  `test_penny_exit_lifecycle.py`: 27 pass.
- [ ] Forward evidence: count `target_paper` / `profit_lock_paper` closes against
  `protective_stop_paper` over 10+ sessions. This is not qualification.
- [ ] Diagnostic replay arm after round-3 scoring (seen data, labelled).

## October 5 (night) — audit remediation slice 1

- [x] C1: post-dispatch failures keep the Momentum/EXEC lock
  (`executor.js`, `momentum-execution.js`, `index.js`, `routes/orders.js`).
- [x] Partner informational surfaces resume while advisory is unqualified;
  RV refresh datetime fix (`partner_orchestrator.py`).
- [x] Kite acquisition retries transient network failures.
- [x] Verification:
  - Gateway `npx jest`: 472 pass, 4 skip, 18 fail. The 18 failures are
    pre-existing (`db.test.js`, `backlog-reconciliation.test.js`: better-sqlite3
    has no native Windows build); the same 18 fail with these changes stashed.
  - New `tests/unit/momentum-execution.test.js` 3/3 pass; the retry test fails
    without the fix.
  - New executor post-dispatch tests pass.
  - Python partner modules: 116 pass. The new silence tests fail without the
    fix.
- [ ] Owner merges and rebuilds Production; confirm a partner morning brief on
  the next trading day.
- [ ] Penny profit protection (after round-3 scoring).

## October 5 (evening) — expiry-day paper book

- [x] Researched expiry-day dynamics and wrote the
  [design doc](2026-10-05-expiry-day-paper-book.md) covering:
  - the closing auction and the 15:40 close;
  - SEBI's pending settlement review;
  - evidence on retail losses.
- [x] `expiry_paper.py` (plays A/B/C, ₹2,500 per play per expiry, paper only)
  and a 10 s scheduler job. The research archive window was extended to 15:40.
- [x] Tests: `tests/test_expiry_paper.py`, 11 pass (pure exit and entry rules
  plus a simulated expiry afternoon). Scheduler goldens updated. Full suite
  after the fix: 4,942 pass, 4 skip, and only the 4 known pre-existing
  failures.
- [ ] Owner merges and rebuilds Production before the next expiry (NIFTY, Tue
  Oct 6).
- [ ] First expiry: confirm the ticks, the box and the Telegram summary.

## October 4 (late) — gateway uid fix and successor inheritance

- [x] Diagnosed the Production `node-gateway` crash loop (read-only): uid 100
  could not write `cache.db` (uid 1000, 644).
- [x] Both images use uid/gid 1000; entrypoints chown WAL/SHM files.
- [x] Verified locally: both images built; on a scratch volume reproducing
  Production ownership, the gateway and engine entrypoints each led to a
  successful `cache.db` write.
- [x] [Inheritance doc](2026-10-04-successor-inheritance.md) written. The
  in-chat reminder was cancelled; the Windows task remains for Oct 5, 17:07.
- [ ] Owner merges and **rebuilds** Production images; confirm all containers
  are healthy.

## October 5 — EDGE overnight study

- [x] Event study on seen Jan–Sep 2026; 1-minute fill and liquidity checks.
- [x] `EDGE_OVERNIGHT` and `CNC_FULL` costs implemented with tests (4 new; EDGE,
  daily-book and Lab suites: 42 pass).
- [x] Code `2298e77`; freeze `1e5c904` committed and pushed before scoring;
  scored once.
- [x] Verdict `NOT_SUPPORTED_STAYS_OFF` (drawdown vs starting capital);
  the results are recorded in full.
- [x] Windows task `Sentinel-Round3-KiteScoring` registered for Oct 5, 17:07.
- [x] The owner approved E1: `edge_overnight_paper.py` (₹25k) with 15:20 and
  09:17 jobs, a separate store and no order capability (5 tests; scheduler
  goldens add exactly the two jobs).
- [x] E2: runtime delivery costs corrected; the EDGE partial-settlement test now
  asserts the exact cost-inclusive P&L.
- [x] Verification: full engine suite 4,930 pass / 4 skip, with the 4 pre-existing
  failures plus the cron-gating guard. After the gating fix, the gating, golden
  and paper tests give 11 pass.

## October 5 — everything on paper, forward evidence

- [x] Slice doc [2026-10-05-forward-paper-evidence.md](2026-10-05-forward-paper-evidence.md)
  (insights from `penny-smart-t4`; no new thresholds).
- [x] `MOM_SELECTIVE` Momentum shadow variant with one NIFTY 50 fetch per scan;
  the funnel and existing variants are unchanged (tests: 4 selective cases,
  integration on/off parity plus exactly one index call).
- [x] `PENNY_SMART_SHADOW_ENABLED=True` (paper only, separate DB).
- [x] Owner's smart-Penny controller and tick corrections committed as verified.
- [x] Live switches verified OFF by default; the Production `.env` overrides none
  (read-only).
- [x] Verification: full engine suite 4,918 pass / 4 skip / 4 pre-existing failures (dev harness, integrated demo, F&O DR fixture, proactive demo); penny/momentum/ops selection with new defaults 1,348 pass.
- [x] Commit `9c5becb`, pushed to `codex/production-correction-hedge-p0`; not merged or deployed (owner merges to `main` on GitHub).
- [ ] Kite January–July acquisition, then freeze and score of the round-3
  studies (October 5, after the owner's login).

## October 4 — smart Penny paper controller and frozen ablations

- [x] Explicit [implementation slice and receipt](2026-10-04-penny-smart-trader-implementation.md)
  maintained before implementation; prior Dev edits preserved.
- [x] Reused adaptive setup state transitions; persistent strength ranking,
  one-shot quote budgets and confirmed-close management. No automatic
  breakeven/partial, widened stop, averaging down or forced trade quota.
- [x] Durable separate paper store, entry risk/cost/cash checks, daily marked-loss
  latch, cross-day equity carry, restart/concurrent dedup and independent exits.
- [x] Default OFF, no real orders/funding; reuse scanner history, bound optional
  held-symbol quote batch and CPU/time/DB impact. F&O AST and adapter isolation.
- [x] Broad regression: 1,410 pass / one skip / one unchanged F&O fixture failure;
  final policy/scanner/lifecycle 74 pass (28 new-policy), runner two pass.
  Compilation, diff check, final bound/hash verification and stable atlas passed.
- [x] [Frozen five-arm owner-budget diagnostic](research/yahoo/2026-10-04-penny-smart-t4/freeze.json)
  distinguishes ranking, entry/risk, exit and combined policies. Both windows
  are already examined; zero-trade days and losing arms retained.
- [x] T4 complete with stable bound inputs: incumbent +₹91.7169 / 38 versus
  combined −₹47.5019 / 153; every improvement check fails, stays OFF. Other new
  entry/exit arms also trail incumbent. Daily/stress results preserved.
- [ ] Prospective quote/fill evidence, explicit D1–D4 follow-up slices; untouched
  T3 data/freeze/score remains unavailable. No qualifying profitability claim.
- [ ] Actual live settlement/risk contract, broader exit evidence, point-in-time
  universe/regime/portfolio fidelity and GitHub promotion.
- [x] Dev-local/uncommitted at `a674740`, no push/merge/deployment or Production
  edit. The new DB is opt-in and separate; runtime dependencies unchanged.

## October 4 — authorized Penny corrections and researched strategy

- [x] [Correction contracts and receipt](2026-10-04-penny-corrections-and-relative-strength-slice.md):
  explicit exactly-once old/new stop comparison, effective setting/cost/source
  binding, rounded decision-risk arithmetic, current-date instrument ticks.
- [x] Unknown tick metadata refuses new live orders; existing stop/unwind/exit
  recovery remains available with the legacy fallback. Future promotion needs
  a successful normal universe refresh before any live entry.
- [x] 830 selected tests passed (one skip, existing dependency warnings); final
  price/executor/lifecycle 55 passed, source compile/diff checks and stable atlas.
- [x] Stable five-day source/data freeze and baseline parity: old 18 / +₹15.1765,
  corrected noise 15 / +₹36.4486; seen paper-book evidence only. The first drifted
  run is preserved as invalid and untouched Kite scoring remains unavailable.
- [x] [Primary research and R0–R4 development plan](2026-10-04-penny-consistent-returns-strategy.md)
  separates possible 1% days from unproved daily consistency; preserves F&O.
- [ ] Untouched T3 data/freeze/score; proposed selection and exit ablations.
- [ ] Actual-fill/cost/open-risk budget and settlement-fed daily brake before
  live activation or increased admitted risk; qualification and GitHub promotion.
- [x] Dev-local/uncommitted at base `a674740`; no push/merge/deployment, funding
  or live-flag change, broker call or Production edit. No DB/dependency migration.

## October 4 — independent Penny review and further-development discussion

- [x] [Source/evidence review and primary web research](2026-10-04-penny-efficiency-independent-review.md)
  at pushed Dev `a674740`; required docs revalidated. Production Git metadata
  only read (`044c016`); no new operational performance claim.
- [x] 45 focused tests passed; in-memory counterexamples confirm risk-rounding,
  coarse live snapping, capital shrinkage and the contaminated pending baseline.
  Historical suite totals remain historical; not every branch path was audited.
- [x] Saved proposed sequence with files/contracts, acceptance, rollout/rollback,
  owner-budget daily metrics and F&O noninterference. No 1–2% daily guarantee.
- [ ] Explicit exactly-once stop policies/effective-settings freeze, final-price
  risk arithmetic, instrument-aware execution review and untouched Kite study.
- [ ] Further stop/selection/execution experiments, qualification and any
  separately authorized GitHub promotion/paper observation/live decision.
- [x] Documentation only in this task, Dev-local/uncommitted; no source/config,
  schema/dependency change, broker call, new historical scoring, merge/deployment.

## October 4 — Penny noise-floor stop ON (owner selection) and push

- [x] `PENNY_NOISE_STOP_ENABLED=True` in runtime Penny; tests updated (794 Penny, 4873 engine pass; 4 pre-existing failures).
- [x] Pushed branch `codex/production-correction-hedge-p0` on owner instruction; promotion to Production via PR merge.
- Rollback: `PENNY_NOISE_STOP_ENABLED=false`.

## October 4 — Momentum direct trading + round-3 candidates (Dev only)

- [x] Gateway shared Momentum execution path + auto route (default OFF) + agent wiring.
- [x] Momentum `MOM_SELECTIVE` / `RUNNER_EXIT`, Penny `PEN_NOISE_STOP(_BE)`, Kite history tool,
  parallel study runner, [module testing guide](MODULE_TESTING_GUIDE.md).
- [ ] Kite data (owner login) → freeze → score `momentum-smart-t3`, `penny-noise-t3`.
- [ ] Owner: set `MOMENTUM_AUTO_EXECUTE=true` only after promotion and a passing study.
- Commit `a4f1a54`: engine 4872 passed / 4 pre-existing failures; gateway 465 passed / 18 Windows
  better-sqlite3 binding failures (pre-existing); agent 387 passed.
- Not pushed, not deployed.

## October 4 — SENSEX/NIFTY future-candle recording (Dev only)

- [x] `research_future_candles` job (15:40 IST) + exporter includes SENSEX futures.
- [x] Census/surface goldens regenerated (one job added); new tests 3.
- [ ] Promote via GitHub so Production records from the next session.
- Not pushed, not deployed.

## October 4 — F&O growth slice (Dev only)

- [x] Adaptive risk multiplier + two-strike day halt (live tick, capped-loss book, replay).
- [x] Brakes 3/6/10/15%; cap ₹40,000; lots 2 (3 only when proven).
- [x] Capped-loss book multi-lot within ₹10k × multiplier and 40% pool capital; cost fix.
- [x] SENSEX paper single-leg: NIFTY RVOL proxy, correlation guard, per-underlying
  management, exchange routing, traded-book refresh.
- [x] Vehicle-by-IV implemented, OFF.
- [x] Owner window test Sep 17–Oct 1: drawdown-cut silent-halt bug fixed (one-lot floor);
  live test minimum revised ₹1.5L → ₹2L. Flaky under load: `test_s5_provider_lanes` (passes alone 3/3).
- [ ] SENSEX replay export; BFO live exit evidence/recovery; forward scoring.
- [ ] Owner: review and approve promotion via GitHub.
- Commit `e8d93c3`: full suite 4854 passed, 4 skipped, 4 failed (pre-existing, listed in the slice).
- Not pushed, not deployed; Production only read.

## October 4 — F&O replay, candidates and speed (Dev only)

- [x] Read-only export of the Production research archive (14 sessions, 166 MB, local only).
- [x] `fno_entry_plan` / `entry_halts` extracted (behaviour-neutral: 520 → 534 F&O tests pass).
- [x] Full-policy replay; parity 8 of 9 live paper trades.
- [x] `fno-trader-v1` frozen (`d973f05`) then scored: shipped baseline best; candidates OFF.
- [x] Fast exit loop + bar-close trigger implemented, serialised by one lock, default OFF.
- [ ] Owner: decide whether to paper-enable `FNO_FAST_EXIT_ENABLED` after promotion.
- [ ] Production must be running for the archive to grow; re-export weekly.
- Not pushed, not deployed; Production data volume only read.

## October 4 — T2 Range/Swing/Momentum + CNC audit (Dev only)

- [x] Shared own-cash daily book; EDGE refactor reproduces frozen equity/trades.
- [x] Range, Swing portfolio replays; Momentum next-bar entry + thesis exit.
- [x] Generic pre-registration tool; T2 freezes committed (`68e0754`) before scoring.
- [x] [T2 results](2026-10-04-t2-range-swing-momentum-slice.md): all candidates
  NOT_SUPPORTED_STAYS_OFF; CNC conjunction fired 0 times Jan–Sep 2026.
- [x] Removed superseded gates and the EDGE independent-trial proxy.
- [x] [Testing method guide](RESEARCH_TESTING_METHOD.md) and
  [improvement options + F&O review](2026-10-04-improvement-options-and-fno-review.md).
- [ ] Owner: choose next rounds (Swing round 2, EDGE/Range geometry, F&O archive/replay/tick exits).
- Not pushed, not deployed; no Production edit, settings, schema or F&O change.

## October 4 — T1 Penny/EDGE trader candidates (Dev only)

- [x] Review corrections committed separately (`00fd560`).
- [x] Penny trader policy + replay candidates, pre-registered freeze (`22a7ce6`).
- [x] EDGE own-cash portfolio replay + `EDGE_TRADER_V1`, freeze (`684de3d`).
- [x] Untouched windows scored once; [results](2026-10-04-t1-penny-edge-trader-slice.md):
  Penny V2 and EDGE V1 **NOT_SUPPORTED_STAYS_OFF**; shipped Penny baseline
  +₹63.17 untouched; shipped EDGE −40.17% marked (Jan–Jun, own cash).
- [ ] Owner: decide whether to pause EDGE paper; keep EDGE live disabled.
- [ ] EDGE round-2 geometry hypothesis on 2024–2025 untouched data.
- [ ] Weekly Penny minute archive (Yahoo ~30-day retention).
- [ ] T2 Range/Swing/Momentum adapters; R5/T3 F&O noninterference.
- Not pushed, not deployed; no Production access, broker action, settings,
  schema, dependency or F&O change.

## October 4 — revised adaptive trader plan (latest direction)

- [x] [Adaptive non-F&O trader plan](2026-10-04-adaptive-non-fno-trader-development-plan.md)
  supersedes prior design/order while preserving R1–R5 fidelity requirements.
  Current subset-only helpers, mixed activity/economic evidence and source
  limitations reviewed; primary research and transfer limits recorded.
- [x] Complete module candidates, persistent setup/execution states, alternative
  timing, thesis exits, rejected-opportunity evidence and matched-risk tests
  specified with files/contracts, acceptance, rollout/rollback and remaining work.
- [x] F&O excluded and protected through cash, shared resources and exit authority;
  no strategy/funding/risk/approval change authorized by this plan-only revision.
- [x] Required docs reviewed; documentation link/scope and diff checks recorded;
  source diff preserved from prior review. No fresh test/backtest or profit claim.
- [x] Dev-local/uncommitted at HEAD `434c4cc`, prior corrections/results preserved;
  no Production access, broker action, runtime/configuration/dependency/schema
  change, implementation commit, push or deployment in this task.
- [ ] T0–T3 implementation, data, economics, untouched qualification and F&O
  operational compatibility; any separately authorized GitHub promotion/canary.

## October 4 — independent review and identical Yahoo comparison

- [x] Required docs/source/new commits reviewed at Dev `434c4cc`; explicit
  [correction and R1–R5 plan](2026-10-04-non-fno-independent-review-and-repeat-plan.md)
  recorded before edits. Original plan is partial; source-only research is not
  an active-policy improvement or operational F&O compatibility proof.
- [x] Initial repeat reproduces all 16 old states/windows/metrics exactly.
- [x] Minor Penny retest/profile and Momentum ATR/regime/exit-evidence corrections;
  EDGE independent trials downgraded to PROXY with unvalidated clock/cash limits.
- [x] 130 focused tests passed (existing HTTPX warning), compilation/diff and
  atlas regeneration (241 modules) passed; shipped/F&O/shared runtime untouched.
- [x] Final same-data repeat matches all 16 previous outcomes; three candidate/
  measurement studies and raw/report/source integrity receipts retained. See
  [results](2026-10-04-non-fno-review-and-backtest-results.md): no demonstrated
  improvement; losing/unavailable diagnostics remain visible.
- [ ] R1–R5, sufficient native coverage, qualification and any separate rollout.
- [x] Dev-local uncommitted corrections/docs/results; no Production access,
  broker action, funding/configuration/dependency/schema change, push/deployment.

## October 3 — researched non-F&O development plan

- [x] [Smart-entry/exit plan](2026-10-03-non-fno-smart-entry-exit-development-plan.md)
  records module priority, shipped contracts, primary web sources and transfer
  limits, acceptance, rollout/rollback and remaining work.
- [x] F&O excluded; no interference through capital, shared code/configuration,
  scheduler, DB, quote/broker capacity or exit authority is a release contract.
- [x] Required docs/AGENTS and relevant source reviewed at Dev `4be033a`;
  Yahoo counts distinguish verdicts/selections/fills and five-session sensitivity.
- [x] Documentation-only link/scope/diff verification recorded on delivery;
  no new strategy tests/profit claims, source/configuration/schema changes,
  Production access, broker actions, push or deployment. Updates are uncommitted.
- [x] N1–N3 source slice: named Momentum partial/runner exit lifecycle, EDGE
  next-open lifecycle, default-off Penny context candidate and pure Range/Swing
  candidate gates. See [implementation receipt](2026-10-04-n1-n3-implementation-slice.md).
- [x] F&O isolation held: no F&O source/configuration, shared reservation,
  scheduler, database schema, broker action, Production edit, push or deploy.
- [x] Source commit `65e050a`; 109 focused tests passed (one existing HTTPX
  deprecation), affected modules compiled, diff check passed and atlas was
  regenerated to 241 modules. Dev only.
- [ ] N0 operational F&O compatibility baseline; candidate data coverage,
  matched-cash evidence and all-failure trial ledger; N4 untouched
  qualification and separately authorized observation/GitHub rollout.

## October 3 Yahoo non-F&O interface — latest research receipt

- [x] One script with inclusive dates, current shipped Lab paths and all-module
  reports; no Sentinel candle/trade history or F&O/broker/Production access.
- [x] Yahoo native intervals, 900-day daily warm-up, raw/import/validated hashes,
  no fabricated volume/candles, whole-invalid-day exclusion and visible partial
  universes. Explicit current Penny symbol fallback, no live universe change.
- [x] Requested Q3 primaries preserved; recent intraday/sensitivity studies
  labelled separately. EDGE/Swing/Range evaluator scope remains explicit.
- [x] Current Penny activity demonstrated: 18 recent sensitivity closes;
  Momentum two virtual same-day time exits. No qualification/system return.
- [x] 70 focused tests passed; no overwrite, offline tampering, clock/identity,
  session/interval, isolation and drift contracts checked. Final repeated
  results, compilation/diff and deterministic atlas recorded in the receipt.
- [x] [Usage guide](YAHOO_BACKTEST_GUIDE.md), [plan](2026-10-03-yahoo-all-module-backtest-plan.md)
  and [results](2026-10-03-yahoo-backtest-results.md) are consistent. Source commit
  `df0c379`; all 16 repeat outcomes and 1,203 raw hashes agree. Immediate
  documentation/atlas/clean-worktree verification passed.
- [ ] Complete entry/exit/portfolio fidelity and prospective qualification;
  downloading Yahoo daily data does not close these gaps.
- [ ] Owner-controlled promotion. Dev only, no new dependency, runtime schema/
  configuration change, Production edit, broker orders, push or deployment.

## October 3 current-system test receipt — latest Dev research status

- [x] Frozen dates/current universes before scoring; baseline `556209c`.
- [x] Stopped Production `044c016` stable DB/WAL/universe copied into Dev;
  one read-only collection, raw BLOB preservation, immutable data hashes.
- [x] All 19 module jobs finished; 11 delivered runs match current source;
  7 original/final outcomes agree. Failed and unavailable attempts retained.
- [x] Penny MIS/CNC/joint lifecycle, EDGE/Range evaluator and covered-window
  Momentum diagnostic; full-quarter Momentum and Swing unavailability recorded.
- [x] F&O full-policy/exit evidence rejects preserved; exactly linked recorded
  cash explicitly distinguished from a new current-policy backtest.
- [x] EDGE handle-only cleanup; 28 focused tests passed (existing HTTPX warning).
  Source/data/report hashes, raw-to-compact counts, UTC-normalized actual cash
  checks, compile/diff and regenerated atlas verified.
- [x] [Comprehensive results](2026-10-03-current-system-backtest-results.md),
  [plan](2026-10-03-current-system-backtest-plan.md), machine summary and integrity
  receipt retained. Source commit `4929bea`; immediate documentation consistency,
  deterministic atlas and clean-worktree checks passed; see completion receipt.
- [ ] Owner discussion of improvements; no strategy tuning undertaken.
- [ ] Complete historical context/coverage, Momentum real EOD/partial lifecycle,
  Penny mixed-offset clock normalization, other-book lifecycle/portfolio fidelity,
  exact executable F&O input/exit evidence and prospective qualification.
- [ ] Runtime acceptance and owner-controlled GitHub promotion. This task is
  Dev-local, no schema/configuration impact, push, orders or deployment;
  Production engine remains stopped and was not restarted/edited.

## October 3 P1–P4 receipt (Dev only)

- [x] Recursive local dependency hashes and exclusive snapshot/report publication.
- [x] CLI/Lab regression: 26 passed; one existing httpx deprecation warning.
- [x] Owner account/division ceilings approved: Swing ₹1,000, Penny ₹2,000,
  Momentum ₹3,000, EDGE ₹3,000; transfers allowed.
- [x] P1 shared account-cash reservation: full entry value + calculated entry
  charges + 1% fill buffer, durable across Python/gateway and never applied to exits.
- [x] P3 shared-cash Penny joint lifecycle adapter, correctly labelled
  `PORTFOLIO_PARTIAL`; unresolved exposure remains locked.
- [x] P4 append-only future holdout registry; policy/data/config drift and
  retroactive/reused-as-untouched qualification are rejected.
- [ ] Paper observation of the P1 ledger and FULL_PORTFOLIO evidence for any
  actual qualification remain required before owner-controlled promotion.
- [x] Source commit `919e042` is Dev-only; Python 90-test focused regression,
  gateway 59-test executor regression, compile/diff checks and 240-module atlas
  regeneration passed. The gateway's local native SQLite test ABI mismatch is
  documented; container-native protocol validation remains a release gate.

## October 3 independent post-implementation review — current status

- [x] Audited Dev `4481af0` against the original plan and actual contracts;
  baseline checks: 422 Python and 58 gateway tests passed.
- [x] Recorded small-correction scope and larger follow-ups before editing:
  [independent review](2026-10-03-post-implementation-independent-review.md).
- [x] Corrected known-order reconciliation, unresolved single-leg occupancy,
  malformed order evidence, partial report aggregates/winner exclusion and
  unsupported untouched-holdout certification in Dev.
- [x] Final affected regression: 294 passed, two existing deprecations; atlas,
  compile, review links and diff consistency passed.
- [x] Source commit `284bb4a`; immediate guide/plan/checklist/review consistency,
  atlas reproducibility and clean worktree verified. Receipt is Dev-local only.
- [ ] F1-B common account cash reservation, charges/book budgets and catastrophe acceptance.
- [ ] B0/B1 complete dependency/data/context manifests and point-in-time evidence.
- [ ] B2/B3/B4 full historical lifecycle/portfolio scope; CNC real-data run.
- [ ] B6 prospective freeze/reuse audit, marked equity and session uncertainty.
- [ ] Dev release operational acceptance and GitHub promotion. Production
  resumed after the owner's power cut; read-only declared engine identity
  remains `044c016` and healthy. This review did not restart/edit it. B5 stays excluded.

Older receipts below are historical at their commit. Checked evaluator/lifecycle
slices do not close missing full-system requirements; older open F0 R1-R5 and
CNC adapter tasks were subsequently implemented and independently reviewed.

## October 3 B3 Swing/EDGE evaluator receipt (Dev only)

- [x] Added separate shipped-function evaluator adapters; retained the old
  Swing proxy label.
- [x] Bound daily bar visibility and explicit index/universe requirements;
  incomplete evidence does not become a proxy fill.
- [x] Fixed the shared RSI-history out-of-bounds defect found by B3 binding.
- [x] Focused B3/engine tests passed (149); one existing httpx deprecation
  warning remains.
- [x] Source commit `e349b0b` is Dev-only; no configuration, migration, push
  or deployment occurred.
- [x] B4: Momentum baseline is `MOM_BASE`; Range has an independent
  completed-bar evaluator (70 focused tests, one existing httpx deprecation).
- [x] B4 source commit `3e03916` is Dev-only; no configuration, migration,
  push or deployment occurred. Catalogue consistency was verified after commit.
- [x] B6 evidence-only standard reports, deterministic uncertainty and
  non-overlapping holdout declaration/comparison guard (37 focused tests).
- [x] B6 source commit `60bd989` is Dev-only; no configuration, migration,
  push or deployment occurred.
- [ ] Real-data/Production read-only checks only after Production is restored;
  GitHub promotion remains owner-controlled.

## October 3 B2 CNC receipt (Dev only)

- [x] Exact CNC Connors paper lifecycle replay, with tracker and scanner
  parity ([B2 CNC](2026-10-03-b2-penny-cnc-connors-lifecycle.md); 14 + 7 tests).
  This completes the declared paper lifecycle slice, not historical portfolio context.
- [ ] Predeclared CNC real-data run once Production is running again
  (read-only collector).
- [x] B0 and B3; [ ] B4 and B6 (B5 excluded by the owner).

## October 3 F1-A receipt (Dev only)

- [x] Owner's "no extra margin" definition recorded; read-only audit of every live entry path.
- [x] Own-cash entry guard in the gateway and the Python broker client
  ([F1-A](2026-10-03-f1a-own-cash-no-leverage-guard.md)); gateway 58 / Python 16 tests; full Python suite 4733 passed
  (4 pre-existing failures).
- [ ] Owner decisions: Penny live caps (2,500 against 2,000), Swing/Momentum
  book-level allocation, EDGE notional cap.
- [ ] GitHub promotion; the first live EXEC after deployment should show an
  `entry_own_cash_preflight` log line.

## October 3 B1/B2 receipt (Dev only)

- [x] Plan slice before source changes: [2026-10-03-b1-b2-data-contracts-and-penny-lifecycle.md](2026-10-03-b1-b2-data-contracts-and-penny-lifecycle.md).
- [x] B1 bar data contracts (`research_data_contracts.py`): 29 warnings-fatal tests.
- [x] B2 exact classic Penny MIS lifecycle (`penny_lifecycle_replay.py`):
  22 warnings-fatal tests, including live-scanner parity at every minute and
  a mutation check on the clock.
- [x] Lab `penny_breakout_mis_lifecycle_1m` (`LIFECYCLE`) and CLI
  `--strategy lifecycle`: 6 CLI tests; existing baseline path unchanged.
- [x] Broad regression: 809 passed, 1 skipped (known Starlette/HTTPX
  deprecations only).
- [x] Predeclared read-only Production-data runs archived. Primary: 3 trades,
  +₹31.52. Sensitivity: 5 trades, +₹81.12. No profitability claim.
- [ ] Owner decisions: classic Penny kill-switch wiring (currently inert);
  minute capture through 15:00 for open positions.
- [ ] CNC Connors exact adapter; B3–B6; point-in-time universe and regime.
- [ ] F0 R1–R5 (independent review) and F1 remain open; GitHub promotion of
  these Dev commits.

## October 3 independent F0 review (supersedes source-complete receipt)

- [x] Review F0-A–E against actual source and isolated adversarial fixtures:
  baseline 111 passed, one known Starlette deprecation, normal exit.
- [x] Correct missing-DB creation by shared readers and false unavailability
  after verified terminal zero-fill recovery; three new regressions pass
  warnings-fatal, preserving all exposure and existing exit authority.
- [x] Final six-file selection: 114 passed, one known Starlette warning,
  normal exit; compilation/atlas (229 modules)/whitespace checks passed.
- [x] F0-R1: fee-inclusive exposure conservation after reservation consumption
  ([R1 slice](2026-10-03-fno-f0-r1-fee-inclusive-exposure.md); 11 warnings-fatal tests; Dev only).
- [x] F0-R2: single dispatch ownership, halt-safe retries and ambiguous-entry
  recovery retaining capital until verified resolution ([R2 slice](2026-10-03-fno-f0-r2-dispatch-ownership.md); 37 tests).
- [x] F0-R3: partial cash, future-clock rejection and completed-trade loss streak
  ([R3 slice](2026-10-03-fno-f0-r3-cash-clock-completion.md); 20 tests). Run its Production pre-deployment SQL check first.
- [x] F0-R4: broker payload contents and immutable entry/cost evidence binding
  ([R4 slice](2026-10-03-fno-f0-r4-broker-payload-binding.md); 18 tests).
- [x] F0-R5: transactional existing caps and post-admission-wait action clocks
  ([R5 slice](2026-10-03-fno-f0-r5-occupancy-and-clocks.md); 12 tests; DR race 2 -> 1 structure).
- [ ] GitHub promotion and actual paper/recovery observation; Production
  remains `044c016` and has no shared-risk module at inspection.

Full files/contracts/acceptance/rollout/rollback and final verification:
[independent review](2026-10-03-fno-f0-independent-review.md). B1/B2 remains
pending; tests and source commits do not establish profitability or deployment.

## October 3 continuation receipt

- [x] Deep successor inheritance and shipped-module/F&O safety plan.
- [x] Existing Penny baseline executed: zero trades on a valid two-stock sample;
  earlier unavailable samples preserved; no strategy profitability claim.
- [x] Inert offline CLI and research-only SQLite reader closure; 4 CLI + 11
  replay warnings-fatal; combined 82 passed with one HTTPX deprecation warning.
- [x] F0-A Dev foundation: fail-closed cross-book cash/exposure view and
  transactional one-way reservations; 49 focused F&O checks warnings-fatal;
  source commit `7b86d85` (Dev, pushed; Production untouched).
- [x] F0-B paper admission binding: both books reserve fee-inclusive worst-case
  cash, then atomically consume their receipt with the position insert; exits
  remain allowed. Source commit `0ba2d29` (Dev; pushed). Shared
  loss/drawdown and partial-settlement work remains.
- [x] F0-C shared day/week/month/drawdown (and existing consecutive-loss)
  entry decisions for both paper books: all exact F&O terminal/partial cash is
  common, invalid evidence fails closed and exits remain outside entry halts.
  Dev-only verification: 24 warnings-fatal focused; 79 normal wider F&O tests;
  implementation commit `bc666fe` (local only, not pushed or deployed).
- [x] F0-D verified single-leg partial-settlement residual exposure: recovery
  quantity/generation, exact ledger cash and pro-rata max loss are bound by
  the shared view; mismatches fail new entries closed. Dev-only verification:
  10 warnings-fatal shared-risk tests; 32 shared-risk/recovery tests with the
  known warning-producing ASGI route test deselected; 80 broader F&O
  risk/DR/orchestrator tests passed normally. Source commit `7b77341` is
  Dev-local, not pushed or deployed.
- [x] F0-E receipt-backed partial cash integrity: immutable recovery receipts
  retain entry/fill/gross/cost/net economics; the shared view verifies their
  broker-evidence digest, ledger cash/generation and residual exposure before
  release. Missing legacy partial economics fail entry closed, never guessed.
  Dev verification: 32 focused warnings-fatal; 150 broader F&O tests normally;
  the warnings-fatal wider selection surfaced one existing socket warning.
  Source commit `a9fef57`; Dev-only, not pushed or deployed.
- [ ] F0 operational acceptance: observe paper admissions and recovery evidence
  after GitHub promotion. F1 cash-only broker/margin preflight still precedes
  live funding.
- [ ] F1 owner cash-only funding semantics, broker initial/final margin and
  catastrophe acceptance before live allocation; no live spread authorisation.
- [ ] B1/B2 interval/zero-volume/session data contracts and full classic Penny
  lifecycle; remaining B0–B6 adapters/provenance/portfolio/holdout work.
- [ ] R6 deployed evidence and separate partner qualification/canary.

## October 2 F&O profitability assessment

- [x] Dev-only read-only history CLI; 12 focused warnings-fatal tests; executed
  against Production SQLite without edits/restarts/provider/order/message calls.
- [x] Recent linked positive paper and older unreconciled negative results
  reported separately; no current-policy profitability or allocation claim.
- [ ] Obtain licensed historical executable option quotes and contract masters.
- [ ] Full current-policy causal replay, shared capital/cost stress, independent
  holdout and prospective paper acceptance per the profitability assessment.
- [ ] Any live pilot/funding requires separate owner authorization.

## October 2 release checklist

- [x] R1–R5 source completed and pushed (R4 `c118598`, R5 `addf46b`).
- [x] Production `.env`: AI-safe keys appended; backup `.env.bak-2026-10-02`; render verified.
- [ ] Merge the GitHub PR into Production and recreate containers (operator).
- [ ] Post-deployment read-only checks listed in NEXT_AGENT_PLAN.
- [ ] Backlog `apply` only after reviewing `report` (operator approval).
- [ ] When the AI returns: `ENABLE_NEWS_CLASSIFIER=1`; diagnostics opt-in after verification.
- [ ] R6 operational acceptance gates.

## October 2 review priorities R1–R3

- [x] R1: evidence-bound S6 replays (DR v2 and single-leg binding/reconciliation). 49 tests warnings-fatal.
- [x] R2: gateway backlog report/apply with idempotent receipts; dead-letter acknowledgement. Node 20 suite 471 passed.
- [x] R3: S10 diagnostics, once-only completion updates, strict worker shutdown. Agent 383 / engine bridge 74 passed.
- [ ] Operator: review the backlog `report` in Production, then approve `apply` separately.
- [ ] Deploy the engine diagnostics allow-list, then enable `OPTIONAL_AI_REPORT_DIAGNOSTICS`.
- [ ] R4 (S3 retention), R5 (S7/S8 learning), R6 operational acceptance.

## October 2 continuation review — current acceptance

Use [the independent S7–S10 review](2026-10-02-s7-s10-independent-review.md)
and NEXT_AGENT_PLAN.md's top section; older checkboxes are historical receipts.

- [x] Review new commits and four pending S10 files; preserve unrelated user
  fixtures/audits/Jev artifacts and leave Production untouched.
- [x] Small S10 deadline/retry, S8 cash order/day/coverage, S7 freeze and minimal
  reproduced test-loop corrections; no config/schema/order/authority change.
- [x] Agent 368 warnings-fatal; focused research 28 warnings-fatal; expanded
  engine 1016 passed with six recorded warnings; daily/partner 48; Penny five;
  Node health two; Compose eight and rendered 500 MiB.
  Expanded process hung after its pass summary and required stopping its
  verified Dev PID; clean teardown remains open. Focused checks exited normally.
- [ ] R1: full DR typed source/leg/economics/observation/cash and freeze binding;
  both single-leg raw clocks/tokens and position-economics/cash binding.
- [ ] R2: supported S9 read-only reconciliation and separately reviewed
  idempotent expiry/resolution migration, with receipts and race tests.
- [ ] R3: bounded S10 cause/stage status, once-only valid original-message
  annotation update and strict worker/transport lifecycle tests.
- [ ] R4: S3 bounded CSV capacity/off-path writes and durable elapsed/market-
  hours summaries; actual peak-session/prior-boot retention verification.
- [ ] R5: S7 source-bound thesis/bar eligibility and separate constrained equity/
  correlation research; full S8 learning analytics and versioned proposals.
- [ ] S1/S2 deployed keyed cash/schema/recovery and three market sessions;
  S4 five reconciled paths; S6/S7 newly frozen future HOLDOUT review.
- [ ] S5 frozen protocol, initial 20-session target with adequate closes/coverage,
  authorized qualification and separate delivery canary. No guaranteed tips date.
- [ ] Remaining Windows socket/aiosqlite/coroutine hygiene: minimal reproducer
  only; no warnings-clean full suite is claimed. Promote via GitHub only;
  this review does not push/deploy or send messages.

## October 2 independent S1–S6 review receipt

- [x] S7a: capital-skipped candidate economics and passive paths; frozen
  first-arrival / fixed-equal / risk-proportional common-book replay. 11 tests
  warnings-fatal; cross-phase 1114 passed. No sizing or exit change.
- [ ] After promotion: freeze the allocation manifest before the next session;
  evaluate holdout batches only. S7b holdout acceptance remains open.
- [x] S7b: inert frozen completed-bar continuation versus bounded-pullback
  no-chase research; no-fill/path outcomes, gap/deadline validation and
  distinct thesis/state re-entry condition are explicit. Rejected evaluator
  receipts are available through a bounded isolated-shadow near-miss view.
  Focused timing/shadow suite: 18 passed warnings-fatal. No entry/exit/sizing,
  broker, AI, Production or authority change.
- [ ] Freeze S7b before a new session and evaluate only post-freeze HOLDOUT
  observations; do not promote a timing hypothesis from development evidence.
- [x] S8 initial read-only daily decision-quality report: distinct book/mode/
  policy evidence, partial versus terminal cash, rejected-receipt visibility
  and per-version drawdown where supported. Selection remains human review
  only. Focused warnings-fatal tests: 2 passed; no Production change.
- [ ] S6 spread prototype has mechanism tests, not verified packet/economics
  binding. R1 source correction is required before HOLDOUT interpretation,
  followed by independent review; no runtime authority.
- [x] S9 initial truthful operator-state slice: additive Penny attempt/completed
  clocks and bounded outcome; IST per-source ledger facts with paper books
  kept separate; evidence-labelled Telegram status/dead-letter backlog; health
  probe deadline cleanup. Focused Node health (2), operator status (14) and
  Penny health (5) checks passed. Dev-only; no queue, order, broker, database
  migration or Production change. Source commit `5c9834a`, not deployed.
- [ ] S9 operational backlog handling: review a read-only expiry/reconciliation
  report and a supported idempotent migration for stale requests/callbacks,
  unsynced orders and historical dead letters. Preserve audit records; do not
  use ad-hoc Production SQL or resend stale trade instructions.
- [x] S10 first source-validity slice: optional-AI review excludes stale,
  undated and timezone-unverifiable source classifications instead of expiring
  the whole advisory review; rendered context marks the exclusion as
  `NEWS_UNAVAILABLE`. Focused agent/queue suite: 55 warnings-fatal passed.
  Dev-only; no authority, capital, entry, broker or Production change.
- [ ] S10 remaining: bind provider transport/retry to the task's remaining
  deadline, update the original alert when an annotation completes, then
  collect post-promotion evidence under the existing advisory policy.
- [x] S4 runtime wiring: equity paths attached to the existing research request,
  bounded background writer, deadline-close policy, per-entry adapter
  exclusion. End-to-end test plus 1091 selected tests passed. No Production
  environment change needed (defaults apply; `.env` has no override).
- [ ] After promotion: confirm `momentum_paper_paths` writes in collection runs
  and five reconciled fresh lifecycles.
- [x] Review response: S6 one-entry fee allocation and verified archive pairing
  (`ea8695d`); S3 crash-recoverable rotation (`c054bf3`); S4 typed
  byte-bound path envelope (`bfd343d`). Regressions fail on prior source;
  1024 selected tests passed. Dev only, unpushed.

- [x] Revalidate phase commits/contracts and rendered Dev Compose, not just
  prior completion claims. See `2026-10-02-s1-s6-independent-review.md`.
- [x] Small Dev corrections: DR token/finite prices, passive clock/price
  validation, exact-leg paired future receipt, ambient quote lane, fee/source
  freezes and independent candidate parameter copies. No trading authority,
  exit policy, schema, provider request/rate or Production change.
- [x] Expanded affected suite 948 passed; isolated warnings-fatal checks
  54 DR/S6, seven passive S4 and 11 S5 passed. Broad warnings-fatal socket
  hygiene remains explicitly open. Compose verifier eight passed, rendered
  retention 500 MiB; compilation and atlas (222 modules) passed.
- [ ] S3: recover manifest/state failures across rotation, bound/offload
  writers and preserve durable elapsed/session distinctions; prove actual
  full-session and prior-boot retention after promotion.
- [ ] S4: typed provider-byte/quote binding, bounded existing-fanout integration,
  post-close paths, saturation tests and five fresh reconciled lifecycles.
- [ ] S5: frozen protocol, independent future sample, reviewed qualification
  package and separately authorized delivery canary. No guaranteed tips date.
- [ ] S6: strict raw-packet/contract/clock/conflict and economic/cash binding,
  versioned one-entry/multiple-exit candidate fees, DR spread exit experiment
  and future paired holdout review before any paper-policy promotion.

## October 1 consolidated planning receipt

- [x] Read October 1 audit and cross-check it against Production ledger,
  admissions, retained contract master, collection attempts and telemetry.
- [x] Correct penny/momentum balance confusion, bearish-view versus option-sale
  confusion, and market-hours versus post-market scheduler conclusions.
- [x] Record configured DR lot mismatch plus unpriced/non-atomic settlement
  hazards; no historical incident or corrected cash is fabricated.
- [x] Save [the ordered smart-trader plan](2026-10-01-smart-trader-consolidated-plan.md),
  with files/contracts, reproductions, acceptance, rollout/rollback and effort.
- [x] Implement S1 in Dev: exact selected-contract lot/identity, unresolved
  hard-flat state, atomic/idempotent cash settlement and model-versus-cash
  reporting. Focused warnings-fatal tests: 24; affected F&O suite: 84 passed,
  one deselected timing-sensitive recovery test, and one existing Starlette
  deprecation. Additive migration only; Dev-local,
  unpushed/not deployed at this receipt. Review/push via GitHub and inspect
  deployed receipts before considering S1 operationally complete. Source
  commit: `9e26e1b` on `codex/production-correction-hedge-p0`.
- [x] Implement S2 in Dev with focused regression coverage and receipts.
  October 2 initial sub-slice: management provider reads now have explicit
  5-second exit / 10-second DR snapshot caps with cancellation-joined degraded
  paths and bounded read outcomes; 34 focused checks pass. Remaining: action
  clocks, priority, detailed timing and deployed evidence. Dev-only source
  commit `5ae54a8` is unpushed/not deployed; no broker/settlement/admission
  mutation is deadline-wrapped.
- [x] Implement S2 provider-stage timing/attempt evidence,
  quote-age evidence and refreshed real action clocks. Focused validation: 59
  passed; compilation/atlas passed. Earlier full-completion claim is superseded
  by the independent review below; no cadence/rate increase was made. Source commit
  `d2319e2` is local, unpushed and not deployed.
- [x] Independently review S1/S2; correct post-read/final action clocks,
  frozen signal cutoff, timezone/partial quote-age evidence and scheduler
  completion-log retention. See `2026-10-02-s1-s2-independent-review.md` for
  commands/results and limits. Dev only; existing user changes preserved.
- [x] Finish S2 exact-leg DR management reads, shared-provider priority/fairness
  and DB-wait/timeout-stage attribution. Exact retained legs are never rebuilt
  from a nearest chain; bounded three-admission management priority preserves
  normal fairness and original provider capacity; DB elapsed is honestly
  labelled inclusive of lock wait; cancelled deadlines are partial/unknown.
  Focused checks: 105 passed/one known skip; isolated warnings-fatal DR/Kite:
  53 passed/one known skip. Broad warnings-fatal aggregation still exposes two
  unrelated unclosed-socket warnings. Dev only, pending GitHub promotion.
- [x] Implement S3 evidence retention in Dev: rendered Python-engine logging is
  `20m x 25` (500 MiB); momentum/penny CSVs rotate by IST session into
  SHA-256-manifested archives without routine deletion; final scheduler facts
  are retained in daily outcome/stage rollups before raw-tail pruning. S3
  focused: 57 passed; warnings-fatal rotation/summary: 13 passed; Compose
  verifier: 8 passed. No data migration/deletion, broker, AI authority or
  Production recreation. Rollback is GitHub reversion without archive removal.
- [x] Implement S4 admission-capital and passive equity-path evidence in Dev:
  admitted outcomes retain bounded fixed-pool/cash/deployment/risk/fee policy
  facts and a precise `zero_shares` reason; the INR 50,000 configured benchmark
  is explicitly not drawdown-adjusted. Opened keys seal canonical admission
  packet bytes and an audit-recomputed SHA-256 receipt. Exact-key passive path
  subscriptions preserve original quantity through scale-outs. The caller-fed
  collector accepts only already-observed packet bytes and provider/receipt
  clocks, never fetching data itself; the read-only adapter rejects forged
  bytes, wrong ticker/key, invalid gaps/clocks or missing exact deadline data.
  Focused S4 tests: 73 passed; compilation passed. Additive Dev-only SQLite
  evidence; no strategy/sizing/exit, broker, AI, deployment or Production edit.
  Rollback via GitHub reversion/collector disablement retains evidence.
- [x] S5a: partner candidate persistence/protection use the live action clock;
  explicit replay stays frozen; stale quotes still reject. Late-chain
  regression reproduces the September 30 `stale_or_future_leg_quote`
  rejection on the old source. Partner/hedge/scheduler suites: 373 passed.
  Dev only; no threshold, qualification, profile, delivery or message change.
- [x] S5b: owner-approved `bulk` limiter lane for momentum screener fetches
  (normal ahead, at most three normal admissions while bulk waits; management
  unchanged; rate/burst/concurrency unchanged). Research requests the future plus
  exact active legs first, then the ladder, and records per-call timing.
  141 passed/one skip; warnings-fatal subset 24 passed. Pre-existing partner
  fixture ordering errors are reproduced on clean HEAD; follow-up only.
- [x] S6a: frozen read-only exit experiment (`momentum_exit_experiment.py`):
  manifest freeze/verify, DEVELOPMENT/HOLDOUT labels, thesis-confirmed time
  stop/target extension, exposure and cost-stressed paired metrics. 13 tests
  warnings-fatal; momentum suites 125 passed. No runtime caller.
- [x] S6b step 1: extract the live single-leg F&O exit ladder into pure
  `fno_exit_rules.py` (behaviour-preserving; characterization and 20,000-case
  differential tests; F&O/scheduler suites 397 passed).
- [x] S6b step 2: frozen single-leg F&O exit experiment and read-only
  archive packet adapter; shared metrics module; AST-based no-caller guards.
  30 experiment/ladder tests warnings-fatal; related suites 110 passed.
- [ ] After S4 paths are collecting: freeze the S6 candidate before the next
  session and evaluate HOLDOUT entries only; F&O exit experiments separately.
- [x] S5c: read-only `partner-delivery-blockers` report (ordered per-candidate
  blockers, aggregate attempt/idea disagreement, registry facts, labelled
  current-flag projection; `mode=ro`, never creates DBs). 10 passed
  warnings-fatal; CLI/qualification/partner regression 110 passed.
- [ ] Run the blocker report read-only on Production after promotion; then
  freeze the S5 protocol before any fresh holdout session.
- [ ] After promotion, measure screener elapsed (estimate +10–20%), research
  cap count, `provider_timing` and penny skips on three deployed sessions.
- [ ] Configure S4 path caps, connect an existing quote fanout without adding a
  provider request, then collect five fresh reconciled passive lifecycles.
  These are instrumentation acceptance only, not proof of profitability,
  partner qualification, deployment or trading authority.
- [ ] Before deployment, verify host free space, preserve prior-boot logs and
  collect a complete market-session volume/rotation receipt. This does not
  prove profitability, partner qualification or operational deployment.
- [ ] Inspect at least three complete deployed sessions; no tests establish
  profitability, partner qualification or operational deployment.
- [x] Reproduce optional-review expiry from mixed fresh/stale/undated sources;
  inspect queue/deadline/completion visibility without provider/message calls.
- [ ] Implement S10 context/expiry/deadline fixes and bounded completion updates,
  preserving paper autonomy, source truthfulness and owner EXEC authority.
- [ ] Preserve paths/coverage; freeze future exit/allocation/partner studies.
- [ ] Complete compatible partner qualification and authorized delivery canary.
- [x] Production unchanged; this receipt is planning only. No new software
  tests, source changes, deployment or profitability conclusion are claimed.

## September 26 economic-binding correction

- [x] Require original entry economics as well as exact admission identity;
  reject altered replay size/time/price/stop/target/optional exit inputs.
- [x] Retain immutable bounded snapshots atomically with opened admissions;
  keep legacy/corrupt evidence unavailable and preserve trading authority.
- [x] Validate 42 research/audit tests with warnings fatal; 122 affected tests
  pass with one existing Starlette lifespan deprecation warning.
- [ ] Promote through GitHub; collect fresh snapshot-bearing admissions and
  provenance-verified LTP paths, then review a predeclared reconciled sample.
- [ ] Independently qualify partner research and authorize a transport canary.
  Production remains untouched by this correction.

## September 25 adaptive-trader product decision (plan only)

- [x] Preserve autonomous deterministic momentum paper trading and explicit
  owner EXEC approval for every new real-money momentum entry. Reject an
  unrequested default AI veto on classifier timeout.
- [x] Add the [adaptive trader roadmap](2026-09-25-adaptive-trader-vision-plan.md):
  opportunity/thesis lifecycle, paper-only paired exit study, predeclared
  strategy basket, costed allocation research and separate partner authority.
- [x] Implement the first Dev paper-only exit comparison according to
  [the exit-study slice](2026-09-25-adaptive-exit-study-plan.md): source-bound
  chronological LTP evidence, net costs, deadline/gap checks, drawdown and
  explicit unresolved paths.  `momentum_exit_study.py` is no-runtime research
  code; focused acceptance passed 13 warnings-fatal tests and the affected
  momentum surface passed 109 with one existing Starlette lifespan warning.
  Source commit `cbc5fca` is pushed on the Dev branch and not deployed.
- [ ] Preserve actual timestamped quote packets and run the comparison over a
  predeclared bounded momentum-paper sample.  Keep incomplete evidence marked
  `INSUFFICIENT_EVIDENCE`; obtain independent future holdout before any
  owner-reviewed proposal.  No result authorizes live exits, orders or partner
  advice.
- [x] Implement the [Phase 2 momentum-paper decision baseline](2026-09-26-adaptive-decision-baseline-plan.md):
  retain new admission-to-position-to-cash keys, audit them read-only, and
  label all legacy/unlinked lifecycle evidence unavailable. Focused acceptance:
  9 warnings-fatal audit/lifecycle tests; affected momentum surface: 194 passed
  with one existing Starlette lifespan warning. Source commit `94871f2` is
  pushed on `codex/production-correction-hedge-p0`, not deployed. No backfill,
  live/paper strategy change or new authority was added.
- [ ] After reviewed promotion, verify the additive `paper_admission_key`
  migration and run the read-only decision audit against fresh paper entries.
  Preserve old unlinked evidence as unavailable; do not infer a strategy edge,
  partner qualification or live authority from the report.
- [x] Implement the [Phase 3 source-bound evidence review](2026-09-26-adaptive-evidence-binding-plan.md):
  future exit-study packets may carry the exact admission key and the
  read-only composite review rejects all heuristic/ticker joins. Focused
  Phase 1/3 tests: 20 passed warnings-fatal; affected paper/replay suite: 214
  passed with one existing Starlette lifespan warning. Source commit `beb7e78`
  is pushed on `codex/production-correction-hedge-p0`, not deployed. No runtime
  authority, strategy, allocation, exit, broker, EXEC or partner behavior
  changed.
- [ ] After reviewed promotion, retain a predeclared sample of fresh keyed
  admissions and complete LTP paths; run the Phase 3 review and preserve every
  unavailable/unresolved row. Run the frozen strategy-basket comparison only
  on later held-out sessions. No report can qualify advice or change a trade.

## September 25 Production audit response (plan only)

- [x] Reconcile the deployed merge and 25 September paper ledger read-only;
  correct the paper-admission table name and verify TENNIND `opened` plus
  PARADEEP `zero_shares`. No speculative migration is required.
- [x] Separate post-close container replacement from unproved Docker log
  rotation, informational F&O parity warning from entry veto, and expected
  post-close penny health staleness from a proven restart defect.
- [x] Verify a saved general INTRADAY profile, 165 collection attempts per
  index on 25 September, six SENSEX candidate decisions and zero general
  qualifications. The hedge phase's 0/7 staging counter is separate.
- [ ] Execute the ordered [September 25 plan](2026-09-25-production-audit-response-plan.md):
  release-spanning forensic logs, three-session deployed coverage/safety
  observation, packet-level parity diagnosis, next-session penny recovery,
  and predeclared held-out general partner research/review.
- [ ] Any TEST canary, advice, broker action or Production deployment requires
  its separate authority and evidence. This documentation change grants none.

## September 24 P2 F&O audit evidence and financial interpretation (Dev)

- [x] Preserve the first-reject contract and add only the passed-gate prefix
  plus active-switch evidence to future F&O signal rows.  The trace proves
  preceding gates, never hypothetical later sizing/execution/admission.
- [x] Add a strictly read-only daily audit builder/CLI: it refuses to create a
  missing database, groups repeated rows as one decision unit, exposes
  switch-policy thresholds/evidence, and labels legacy evidence unavailable.
- [x] Separate `TRADE_PARTIAL` cash events from `TRADE_CLOSED` outcomes by
  FNO_PAPER/FNO_LIVE, mark costs unavailable where the ledger lacks them, and
  emit no expectancy/qualification verdict.  Focused suite: 84 passed;
  broader F&O/performance/division suite: 376 passed with two pre-existing
  framework deprecation warnings; compilation passed.
- [ ] After reviewed promotion, run `fno_audit_report.py` read-only against a
  retained F&O database for a logged-in session. Compare its decision-unit and
  switch evidence to raw rows; do not call repeated leg rows independent trade
  opportunities or infer an edge from daily paper P&L.

## September 24 P2 classifier latency containment (Dev)

- [x] Identify the owned retry mismatch: the 1-second informational classifier
  reused the analyst client with `MINIMAX_MAX_RETRIES=1`.
- [x] Construct and select an isolated classifier client with
  `CLASSIFIER_MAX_RETRIES=0`; retain the analyst review client's existing
  retry configuration and all review/entry authority semantics.
- [x] Verify direct fallback and agent helper client selection, one bounded
  timeout call returning `UNKNOWN`, unchanged classifier provenance/fallback
  and the complete agent suite: 361 passed. Compilation and atlas regeneration
  passed.
- [ ] After reviewed promotion, observe classifier elapsed/error telemetry on
  real provider calls. Treat a provider service tail as an operational issue;
  do not re-enable retries or change deterministic entry authority without a
  separately reviewed budget and evidence.

## September 24 P1 momentum-paper admission forensics (Dev)

- [x] Record an opaque accepted-signal identity and enumerated immutable
  outcome after the actual paper boundary: opened, already-held, zero-shares,
  disabled, upstream-deduplicated or transaction-failure. No raw signal
  payload, broker route or order capability is added.
- [x] Write normal outcomes with the position transaction; a rolled-back insert
  cannot appear opened. Where the evidence database remains available, retain
  a separate transaction-failure receipt. Bound retained outcomes at 20,000.
- [x] Record repeated accepted signals at the `main.py` alert-dedup boundary,
  not as a decision by the paper opener; preserve a separate immutable attempt
  if a legitimately closed paper position reopens.
- [x] Focused paper/regime/shadow checks cover TATATECH-like repeats, held,
  zero-share, disabled, rollback and retention outcomes plus real boundary
  wiring: 159 passed with one existing Starlette deprecation. This is
  explainability evidence, not strategy qualification.
- [ ] After reviewed promotion, inspect real admission outcomes alongside the
  retained accepted-signal log. Investigate an unexplained missing record; do
  not infer a trade from `opened`, nor a profitable strategy from paper P&L.

## September 24 P1 F&O tick-tail containment and exit-safe telemetry (Dev)

- [x] Read Production logs without mutation and isolate 27 F&O runs at/over
  90 seconds (12 on 23 Sep, 15 on 24 Sep). Their repeatable tail was paper DR
  entry preparation; each showed zero DR opens/exits. Do not infer that all
  broader scheduler skips or any active-exit delay share this cause.
- [x] Bound only the new paper-DR entry's cancellable chain/history reads with
  `FNO_DR_ENTRY_MARKET_DATA_MAX_SEC=20`. Existing DR management, hard-flat,
  single-leg exit handling and the mutation that admits a structure remain
  unbounded by this entry deadline.
- [x] Emit separate DR snapshot/management/entry-input/admission durations and
  `dr_entry_skip_reason`. A stalled-input regression proves cancellation and
  join, named evidence and no order; focused F&O/DR/scheduler checks pass.
- [ ] After reviewed GitHub promotion, compare at least one complete logged-in
  session with the new fields. Keep the 90-second cadence unless evidence
  proves an active risk-management path needs a separate correction. Roll back
  this bounded paper-entry change through GitHub if it worsens exit timing or
  produces unknown-state handling.

## September 24 P1 research quote deadlines and truthful coverage (Dev)

- [x] Replace the between-index-only cap with a per-provider remaining-budget
  boundary that cancels and joins the shared Kite coroutine before return.
- [x] Persist/return cap, elapsed and partial-count fields for normal, deadline
  and error outcomes; expose a named per-index state and exact/unknown active-
  leg coverage gaps without fabricating a quote; rotate first-index ownership
  by deterministic scheduler-slot order across restarts.
- [x] Prove a stalled first NIFTY provider cancels, returns within its cap,
  records the NIFTY active-leg/SENSEX coverage gaps, and leaves no operation
  alive. Prove normal durable telemetry. Focused suite: 54 passed; all
  `test_research_*`: 62 passed; combined collector/scheduler/Kite-client:
  173 passed/one skipped with one pre-existing Starlette lifespan deprecation;
  compilation passed.
- [ ] After reviewed promotion, collect and retain three logged-in session
  receipts showing per-index requested/received active legs, cap count,
  p50/p95/max provider stages, overruns and skipped slots. Do not change the
  60-second cadence or qualify advice from this implementation alone.

## September 24 P0 decision-forensics retention verification (Dev)

- [x] Inspect Production read-only: Python and gateway use `json-file`,
  `max-size=20m`, `max-file=10`; Python's retained 18.13 MiB file spans
  35.897 hours at 0.50 MiB/hour observed, with no rotation confirmed.
- [x] Preserve the existing 200 MiB engine cap rather than enlarge it from an
  unsupported daily-rate estimate; record 104.42 GiB host free space and the
  Docker artifact sizes as bounded evidence, not a peak-rate guarantee.
- [x] Add the rendered-Compose guard and run 8 focused tests plus the live Dev
  `docker compose config --format json` assertion. It exposes no environment
  values and changes no running service.
- [ ] After GitHub promotion, recreate only if a future approved Compose change
  requires it, inspect the effective engine log config read-only, and retain
  opening-to-close logs for three consecutive logged-in sessions. Roll back a
  future retention change through GitHub if disk pressure or log loss occurs;
  do not delete existing evidence.

## September 24 gateway test-lifecycle correction and Dev acceptance

- [x] Stop the Jest-only background holiday refresh from outliving the suite,
  without changing the production engine-refresh default or calendar
  fail-closed fallback.
- [x] Pin the explicit Jest worker/setup contract in the market-hours unit test.
- [x] Compatible Node 20 gateway: 30 suites passed/1 skipped; 461 tests
  passed/4 skipped; natural exit 0. Scripts: 226 passed. Agent: 357 passed.
  Dashboard: 46 passed and production build completed. Atlas regenerated to
  211 Python modules.
- [ ] Obtain a fresh clean full `python-engine/tests` process exit for the
  receipt. This is test-runtime/CI hygiene—not an unimplemented product
  feature. Prior full receipts completed assertions before retained aiosqlite
  workers; diagnose an owned leak with a minimal reproducer before changing
  application teardown or suppressing warnings globally.
- [ ] GitHub promotion, stamped deployment verification, retained-data backup,
  real-session collection/reconciliation, a saved INTRADAY profile, genuine
  held-out qualification and an explicitly authorized Telegram canary remain
  operator/research gates. Nothing here sends an order or a partner message.

## September 24 real-research package-builder implementation (Dev)

- [x] Add a root-confined, size-bounded authorization-package assembly CLI; it
  reads immutable full-policy reports and never uses an operational DB default.
- [x] Reconstruct held-out evidence and review from every source report; reject
  mismatched scope/policy/criteria, altered replay bytes, non-approved review
  identities, invalid clocks and non-identical replacement output.
- [x] Verify assembled bytes through the real current authority verifier without
  registering a qualification or granting any delivery/order authority.
- [x] Focused package/replay/held-out/review/authority/CLI suite: 64 passed
  warning-fatal. Broader research/advisory suite: 235 passed with one existing
  Starlette async-generator-lifespan deprecation; the warning becomes a setup
  error only under warning-fatal mode. Atlas regenerated to 211 Python modules.
- [ ] Collect real completed-bar and selected-leg data, freeze a future holdout,
  obtain an independent human review and explicitly admit only compatible
  evidence through the existing registry. Tests and package assembly do not
  establish profitability or authorize partner tips.

## September 24 F&O exit recovery implementation (Dev)

- [x] Authenticate pending-intent inspection and explicit named resolution.
- [x] Verify same-day broker order, trades and net position; retain the bounded
  snapshot/digest and fail closed on missing, stale, conflicting evidence.
- [x] Atomically account partial/full fills and terminal zero fills, preserve
  cumulative P&L and residual risk, and reject stale/concurrent retry claims.
- [x] Broad Python run: 4,493 passed/four skipped, with the sole intentional
  route-golden mismatch; regenerated diff adds only GET/POST recovery routes.
  Route/F&O acceptance then passed 74 tests. Focused recovery/risk after the
  cross-session kill-switch, migration and read-only inspection fixes passed 65
  broker-client/recovery/risk/surface tests. Existing framework
  deprecations remain. Atlas regenerated to 210 Python modules.
- [x] Implementation commit `30a6b8c` pushed to
  `origin/codex/production-correction-hedge-p0`; post-commit scope and
  canonical documentation checked. Existing unrelated worktree files were not
  staged. This new slice is Dev-only until a GitHub promotion.
- [ ] Promote through GitHub, rehearse with real broker evidence and keep live
  single-leg activation a separate operator decision. Older unknown intents
  need statement-level reconciliation; never delete one to force retry.

## September 23 independent remediation completion

Read the [review, migration and recovery instructions](2026-09-21-independent-remediation-review.md)
before taking over. Dev branch: `codex/production-correction-hedge-p0`; reviewed
incoming HEAD `674a6fe`; correction commit `8f8f39f` (post-commit consistency checked).
Production remains untouched. Earlier audit artifacts and pre-existing golden
fixture edits are not part of the correction commit.

- Verify source/ledger index and additive exit-intent/receipt tables on a backup.
- An acknowledged fill retries accounting only; an ambiguous dispatch needs broker
  reconciliation. Preserve evidence and keep live single-leg execution off until
  the operator recovery workflow is ready.
- Mount real immutable authorization packages and confirm exact profile/code/config
  compatibility. Old qualification rows may now correctly block new advice.
- Run read-only readiness with explicit DB/archive/token paths; absent/WARN evidence
  is not delivery-ready. Current token-file metadata is not a broker auth probe.
- Promote only through GitHub and verify all running image identities. Test success
  never substitutes for real strategy qualification, reconciliation or canary consent.

Verification: **4,476 Python passed / 4 skipped**, **460 gateway passed / 4 skipped**
in compatible Node 20; 46 known Python framework deprecation warnings. Syntax,
staged diff and 209-module regenerated atlas checked. No dashboard source changed.

## September 20 Workflow I.4.D provenance correction (Dev tested)

The classifier no longer refetches news after rendering sentiment: Yahoo and
Google are fetched once each and the same frozen items feed both raw and typed
context. Results retain the requested ticker, bounded source URL/name, aware
publication time and source digest; unreliable source metadata fails closed to
UNKNOWN. That includes stale-at-seven-days, missing/naive/future clocks and
invalid/non-HTTP(S) URLs. Classification context is part of enabled cache
identity, while the disabled legacy key is unchanged; the queue independently
guards direct reused-key collisions. Available/unavailable/exception typed
reviews retain structured immutable source provenance and expiry. Sync late
results are payload-free unavailable; READY/CACHED expiry can tighten but never
extend. CLI file input now parses aware RFC/ISO clocks.

Focused warning-fatal acceptance: **185 passed**. Complete isolated agent:
**357 passed**, warning-fatal, network disabled, Dev mounted read-only. Changed
Python compilation and `git diff --check` passed; the code atlas regenerated at
**203 modules**. No engine/dashboard source changed, so their September 19 full
receipts remain the applicable cross-component baseline and were not rerun.
No schema/config default/broker/partner message/order/Production edit or
authority change. Implementation commit **`3495ecb`** passed its immediate
source/docs/atlas consistency review. Implementation and receipt commits
**`3495ecb` + `a4e189f` are pushed** to
`origin/codex/production-correction-hedge-p0`. Real provider
freshness/latency and operator-labelled usefulness
remain Production evidence, not test claims. See the
[plan](2026-09-20-i4d-classification-provenance-plan.md).

## September 19 Workflow I usefulness contract (Dev tested)

The real ten-field optional-AI usefulness snapshot now crosses the agent/engine
boundary without rejection. Strict validation rejects unknown/leakage keys,
booleans, negative/nonfinite latency, invalid or inconsistent cache rates,
inconsistent review totals, invalid verdict buckets, and naive completion
timestamps. Partial historical envelopes remain readable. The hourly
contract-health job now recognizes the real status envelope and runs both the
leakage and usefulness checks. Dashboard evidence includes p95 latency and last
completion, with unavailable legacy fields shown as `—` rather than zero.

Focused engine acceptance: **72 passed/four known framework deprecations**.
Broader optional-AI engine acceptance: **89 passed/five known deprecations**.
Complete isolated agent acceptance: **340 passed**, warnings fatal, networking
disabled and Dev source mounted read-only. Dashboard: **46 passed** and Vite
build passed with the existing outdated Browserslist notice. Whole engine:
**4,117 passed/four skipped/46 known framework deprecations in 209.34s**;
JUnit: `C:/Users/Urveesh/AppData/Local/Temp/sentinel-workflow-i-usefulness-contract-20260919.xml`.
Atlas regenerated at 203 modules; changed Python compilation and diff checks
passed. Implementation commit `8dd2c41` passed its immediate source/docs/atlas
consistency review with a clean worktree and was pushed to
`origin/codex/production-correction-hedge-p0`. No schema/config
default, broker/network call, partner message, order, Production edit, or
authority change. Real Production status evidence and operator usefulness
labels remain open. See the
[plan](2026-09-19-workflow-i-usefulness-contract-plan.md).

## September 19 Workflow G.7 (Dev tested)

The range-reversion simulator no longer chooses the last bar before the entry
deadline and then backdates a modeled fill to an earlier bar. It evaluates only
the first completed post-cutoff decision bar and begins execution after it.
Insufficient/malformed inputs never fall through to generic confirmation. The
comparison protocol removes its stale alias/forced-uncertain rule while keeping
all ordinary evidence gates and no-authority fields. Existing frozen protocols
remain implementation-hash bound and require a new protocol ID.

Focused range/comparison baseline was **76 passed** warning-fatal; corrected
focused range/comparison is **81 passed** and the broader G surface is **222
passed**, both warning-fatal. Whole engine is **4,095 passed/four skipped/46
known framework deprecations in 204.44s**; JUnit:
`C:/Users/Urveesh/AppData/Local/Temp/sentinel-g7-range-causality-20260919.xml`.
Atlas remains 203 modules; changed-source compilation and diff checks pass.
Implementation commit `fefa5a3` contains source, tests, atlas and documentation;
its immediate consistency review passed with a clean Dev worktree. Verification
receipt `bc79325` also passed its immediate review; both commits were pushed to
`origin/codex/production-correction-hedge-p0`. They are not merged, released or
deployed. No schema/config/default, broker call, order, partner delivery or
Production mutation occurred.

## September 19 Workflow F.10A (Dev tested)

The new read-only broker/internal report checks executed imported broker order
IDs against retained live references in both position books and records
missing, ambiguous and insufficient-scope results without granting any trading
or capital authority. A broker cash `MATCH` can no longer suppress a missing
internal order reference. The HTTP and CLI response changes are additive.

This slice has no table migration, history rewrite, configuration/default
change, broker/network call, order submission or partner delivery. It does add
three discrepancy category strings; rollback removes the producer/bridge, but
already appended rows require code that recognizes those values. Bidirectional
economic reconciliation still needs account-scoped internal books, statement
period bounds, universal order IDs, richer immutable fill data and genuine
broker evidence. Focused reconciliation acceptance: **118 passed/21 known
framework deprecations in 6.95s**. Whole engine: **4,090 passed/four skipped/46
known deprecations in 204.15s**; JUnit:
`C:/Users/Urveesh/AppData/Local/Temp/sentinel-f10a-broker-internal-final2-20260919.xml`.
The first whole run exposed an unrelated microsecond clock race in one MTM test
fixture; binding its quote and report to the same instant made that test
deterministic, and the exact final tree passed. Atlas regenerated at 203 Python
modules; changed Python compilation and diff checks passed. Production remains
unchanged. Implementation commit `1dde067` contains source, tests, atlas and
canonical documentation. Its immediate stat/status/guide/plan/atlas review
passed with a clean Dev worktree. Verification receipt `d2735e9` also passed
its immediate consistency review. Both commits were pushed to
`origin/codex/production-correction-hedge-p0`; they are not merged, released or
deployed.

## September 19 Workflow C.C2.SOURCE (Dev tested)

The modeled asymmetric path no longer borrows prices from the earlier decision
book. Each missing-leg estimate retains and uses its own archive-verified
packet hash, clock, bid/ask and quantity; incomplete legacy evidence fails
closed. Held-out admission cross-checks the source and recomputes the fill/P&L,
including rejection of a rehashed source mutation. Focused acceptance: **87
passed** with warnings fatal; broader C: **259 passed**; whole engine: **4,070
passed/four skipped/42 known deprecations in 205.51s**. JUnit is retained at
`C:/Users/Urveesh/AppData/Local/Temp/sentinel-workflow-c-source-binding-20260919.xml`.
No schema/config/data migration, broker call, delivery authority, flag change,
or Production edit. Implementation commit: `e2212cb` on
`codex/production-correction-hedge-p0`; verification receipt: `1a97932`. Both
were pushed to `origin/codex/production-correction-hedge-p0`. See
[the plan and receipt](2026-09-19-workflow-c-asymmetric-source-binding-plan.md).

## September 19 Workflow C.C2.HOLDOUT (Dev tested)

The modeled partial CLOSED path is now held-out ingestible and separately
counted, with negative adverse-entry slippage, degenerate-book fail-closed
behavior, strict provenance validation, and qualification propagation. It does
not claim verified full economics. Focused: **90 passed**; qualification and
held-out: **134 passed**; broader Workflow C/research/orchestrator: **226
passed**, one known Starlette warning; whole engine: **4,069 passed/four
skipped/42 known deprecations in 214.71s**. Atlas regenerated at 202 modules.
JUnit is retained at
`C:/Users/Urveesh/AppData/Local/Temp/sentinel-workflow-c-partial-holdout-20260919.xml`.
System Python lacked pytest, so validation used the checked-in Windows venv.
No schema/config migration, retained-data rewrite, external call, delivery,
broker action, or Production mutation. Implementation commit: `6348fdb` on
`codex/production-correction-hedge-p0`; immediate post-commit source/guide/plan/
checklist/atlas consistency review passed with a clean Dev worktree. The
read-only Production checkout remained at `fef35e7` with its pre-existing
untracked audit/migration files untouched. Commits `6348fdb` and `070e9c0`
were pushed to `origin/codex/production-correction-hedge-p0`. Merge/PR, real
held-out collection, qualification, deployment, and partner delivery evidence
remain unchecked.
See [the slice receipt](2026-09-19-workflow-c-partial-holdout-plan.md).

## September16 current-state override

Momentum/CAS release candidate: pushed Dev commit `ee0a300` schedules live momentum auto-square at 15:13 IST, transfers exclusive ownership from the monitor under a shared lock and enforces a 15:14:30 hard submission cutoff. The path checks before stop cancellation and immediately before submission; a pre-submit abort after cancellation attempts and persists replacement protection and pages the operator. Focused suites:79 passed; scheduler/calendar subset after restoring direct wrapper gates:25 passed; final Python:3730 passed/four skipped/42 existing deprecation warnings; agent:338 passed. The completed pytest receipt retained aiosqlite worker processes, and the exact processes were stopped. No schema/config migration, retained-data rewrite, broker call or Production mutation. Merge, deployment SHA and market-session observation remain unchecked.

Dev started clean/pushed at `6c54b78`; Production read-only checkout is merge `967e07a` and all six containers are up (three application containers healthy), but trading readiness remains false because broker order execution is unverified. Dev has eight commits after the deployed source parent, including the Production-found contract-health alert fix. Do not call those deployed. The new manual-card path has zero qualified strategies, artifacts, ideas or delivered cards; current saved profile/inputs and destination configuration do not substitute for genuine qualification.

Independent J negative review found resolver/calendar payload-binding defects after `00dffbd`; pushed Dev commit `97e62e7` now requires an HMAC-bound exact symbol/source/version response, rejects malformed holiday payloads atomically and expires engine-loaded as well as fallback calendars. It also fixes deterministic SUMMARY verification and serializes operational-coverage SQLite initialization to remove intermittent locks. Final verification: Python3725 passed/four skipped/42 existing deprecation warnings in213.57s; native runtime-matching Node424 passed/four skipped; dashboard43 passed plus build; agent338 passed. The completed Python run left aiosqlite worker threads alive after its receipt, so the exact test processes were stopped and clean teardown remains a follow-up. Merge/deploy/staging CAS captures remain pending; no Production file, service, partner channel or broker was mutated.

## September14 independently reviewed correction (Dev only)

G/C protocol source plus real-simulator/temp-SQLite acceptance are corrected; exact late freeze/output retries preserve immutable history, full manifest/cost/source identity is retained, all declared sessions and outcome states appear, seeded cluster CI matches the opportunity-weighted estimand, actual-price turnover replaces quantity-as-turnover, and every profile has explicit baseline/stress research gates. CLI tests isolate standalone `asyncio.run` in a worker thread; no runtime suppression or scheduler changes.

Command from Dev `python-engine`: `.\winvenv\Scripts\python.exe -m pytest tests/test_comparison_protocol_acceptance.py tests/test_research_cli_strategy_comparison.py tests/test_research_cli_qualification.py tests/test_proactive_intelligence.py tests/test_proactive_execution_research.py tests/test_proactive_exit_research.py tests/test_proactive_portfolio_research.py tests/test_trailing_stop_profile.py tests/test_promotion_bridge.py tests/test_range_reversion_profile.py -q -W error`:156 passed/no warnings6.84s, exit0. Full `-m pytest tests -q --junitxml=C:/Users/Urveesh/AppData/Local/Temp/sentinel-g-protocol-reviewed-20260914.xml`: receipt3304 cases/zero failures/errors/four skips173.475s; process teardown still active at inspection, exit/warning summary unconfirmed. Do not call this a clean full run yet.

Source commit8561820; immediate nine-file stat/status review confirms guide/plan/checklist/atlas and actual-source tests are included. Only the two preserved external golden generated-at edits remain dirty. Only new offline tables/triggers, no operational ALTER/history rewrite, no flags/order/transport authority. Preserve existing protocols; incompatible source identities require a newly frozen ID, never rewriting an old manifest. No push/deploy. F/J claimed closure is superseded by [independent findings](2026-09-14-external-work-independent-audit.md); I, real coverage/heldout results, risk preferences, account reconciliation and D release/session acceptance remain pending.

## September 14 J.10.CLOSURE + independent correction plan

J.10 CAS-branch reachability gate closed `ba91dcc` + `414207e`. J.10.CLOSURE operator-facing SUMMARY.md surface closed `c734e4c` (source, +820 lines, +13 new tests pinning SUMMARY contract + happy-path auto-update hook + critical schema-bug fix) + `b8a490e` (docs, +184 lines, J.10 done-doc + SUMMARY.md + plan/atlas/guide sweep). Critical bug fix during J.10.CLOSURE: `_safe_phase_from_capture` was reading `doc["classifier"]["phase"]` and `doc["phase"]` (top level); the J.3 capture schema stores the bounded phase at `rows[i].classifier_phase`. The gate was silently counting every capture as "skipped". Fixed to iterate `rows[]` and read `rows[0].classifier_phase`. Five fixtures in `test_cas_reachability_gate.py` and one fixture set in `test_cas_reachability_summary.py` were using the legacy shape; both files now use the J.3 schema shape. `docs/j2_captures/SUMMARY.md` is the persistent audit surface; the gate currently returns UNREACHABLE because `docs/j2_captures/` has no operator-supplied staging captures — flipping to REACHABLE is operator work (run probe in staging, review captures), per plan §14.

Independent correction plan (`docs/2026-09-14-independent-correction-plan.md`) closed in 5 source commits:

- `050e58a` — F6 fail-closed capital evidence: `loss_tolerance_pct` now `Optional[float]` (default flips to `None`; no more 25.0 fabricated engineering default); CLI never returns `can_grow_live_capital=True`; explicit `authorization_effect: NONE` field documents the diagnostic-only nature. +5 independent regressions (`tests/test_capital_policy_independent.py`).
- `2133a3c` — F3/F4/F5 writer/account/output contracts: `mark_to_market` `qty` is contract units (no double-`lot_size`); `complete_unrealised_pnl` returns `None` on non-FRESH; legacy fno_dr_book rows return `UNSUPPORTED`; `record_from_evidence_report` writes internal ledger facts under `INTERNAL_UNSCOPED_ACCOUNT_ID`; `_row_to_record` exposes `account_attribution`; `_payload_to_import_kwargs` rejects null/blank identity; `'imported'` key removed (operator can't verify the behavioural claim); byte-identical retry pinned. +7 independent regressions.
- `fd450a3` — F3 reporting follow-up + J.5 holiday reconciliation: `penny_hourly_report` renders 'UNAVAILABLE (incomplete/stale quotes)' instead of misleading `Rs +0`; `main.py` uses `complete_unrealised_pnl`; `market_calendar.NSE_HOLIDAYS_VALID_THROUGH = '2026-12-31'` is the documented static-set validity; `routes_holidays.py` exposes `valid_through` in the response. The pre-correction drift signature Python=20/Node=18 is documented as historical; the post-correction state Python=20/Node=20/drift=0/verdict=ALIGNED is pinned. `main_surface_golden.json` regenerated to include the new `routes_market_session` route.
- `00dffbd` — J/H live CAS eligibility + degraded calendar: NEW `routes_market_session.py` is the single authoritative Python projection (`/market-session/cas-eligibility`, authenticated, `source_version` is a SHA-256 hash of the configured CSV); NEW `services/cas-eligibility.js` is the only Node fetch path (short-circuits outside the 15:15-15:29 IST cash-CAS-affected interval via `isCashCasEligibilityResolutionWindow`); NEW `entrySessionVerdict` chains eligibility with `isExecutionAllowed` (unresolved eligibility returns `allowed: false, phase: 'CAS_ELIGIBILITY_UNAVAILABLE'`). `services/executor.js` and `index.js` call `entrySessionVerdict(signalData.ticker, new Date())` BEFORE any DB UPDATE / EXECUTING transition / answerCallbackQuery — `executor.executeSignal` is never reached; no `EXECUTING` status is recorded. The Node `NSE_HOLIDAYS_FALLBACK` is now the exact ISO projection of `market_calendar.NSE_HOLIDAYS_STATIC` (20 dates); `isHolidayCalendarUsable()` fails closed after `NSE_HOLIDAYS_VALID_THROUGH`. +9 new tests; updated `tests/integration/approved-snapshot.test.js` with `cas-eligibility` mock to prevent regressions.
- `64e22a9` — docs + chore: imported `docs/2026-09-14-independent-correction-plan.md`; refreshed session_phase golden timestamps.

**Final defensive regression** at the close of this slice:

- Python J + F + I + cas-reachability surface: **362/362 PASS** (was 3267/4/1 at J.7 close; +19 new tests across F6/F3/F4/F5/market-session; 0 regressions)
- Node full (excl. db.test): **394 pass / 4 skip / 0 fail** (was 385/4/0 at J.10.CLOSURE close; +9 new; 0 regressions)
- Client full: **40 pass / 0 fail** (unchanged; no client changes)
- Working tree: clean
- Branch: `codex/production-correction-hedge-p0`, 438 commits ahead of origin at this slice's close

The J series is now operationally closed (J.1 → J.2.1 → J.2.2 → J.3 → J.4 → J.5 → J.6 → J.7 → J.7-HARDENING → J.8 → J.9 → J.10 → J.10.CLOSURE = 13 sub-slices). F3/F4/F5/F6 are hardened. The only J-related follow-up is operator-supplied staging captures (gate-flip UNREACHABLE → REACHABLE); the only F-related follow-up is operator-signed `BridgeDecision` + actual release validation under D.

J.10 follow-up operator-surface enhancements (post-CLOSURE):
- `12912b1` per-branch captures catalog in SUMMARY + CLI; gate report gains `captures_by_branch: dict[str, list[str]]`; SUMMARY renders a `## Captures catalog` section with sub-headings per branch (zero-capture branches render `(no captures yet)`); CLI human output gains a `captures catalog:` block; CLI `--json` includes the field.
- `37f585f` end-to-end CLI test coverage (9 tests via subprocess) — pins exit codes, `--json` shape stability (exactly 7 keys), `--update-summary` writes SUMMARY.md, `--summary-path` overrides, `--write` persists JSON report.
- `1c35633` per-branch IST-window runbook in SUMMARY — fixed the legacy `--observation-at 15:22:00 IST` syntax bug (the probe CLI doesn't accept it); replaced with a per-branch IST-window cheat-sheet + two ISO 8601 example commands.
- `2b7a670` `--status` flag for shell prompts and monitoring — single-line output, exit code follows verdict, count-driven branch counting (5 captures on 1 branch = 1 branch captured).
- `181f6ee`, `4630131` docs sweeps to reflect the J.10.CLOSURE + independent correction plan + these follow-up enhancements.

Net J.10 follow-up slice delta: python-engine +18 new tests across 4 commits (3 catalog + 9 CLI + 3 runbook + 3 status). All defensive regressions clean: Python 380/380 PASS (was 3267/4/1 at J.7 close, +113 net); Node 394 pass / 4 skip / 0 fail (was 380/4/0 at J.7 close, +14 net); Client 40/40 PASS (no client changes).

I.4.D source-event classification (5 commits across two sessions):
- `c80e3fa`  bounded classifier module: fixed 8-category `NewsCategory` taxonomy (`REGULATORY`, `EARNINGS`, `M_AND_A`, `GUIDANCE`, `MACRO`, `RUMOR`, `TECHNICAL`, `UNKNOWN`); frozen `ClassificationResult` dataclass (ticker, title_hash 12 hex chars of SHA-256, category, confidence ∈ [0,1], bounded rationale ≤ 280 chars, prompt_version, classified_at); `CONFIDENCE_THRESHOLD = 0.6` (fail-closed: below threshold → UNKNOWN); `CLASSIFIER_TIMEOUT_SEC = 1.0` per-item latency budget; never raises (timeout / parse error / disabled / model exception → UNKNOWN + confidence=0.0); fixed taxonomy — a category the model invents (outside the enum) is forced to UNKNOWN; `DISABLE_CLASSIFIER` forces every result to UNKNOWN (offline / CI / sandbox); `_extract_json_object` parser tolerates `<think>...</think>` blocks (MiniMax-M3 reasoning), `\`\`\`json\`\`\`` fences, leading prose, malformed input. 36 module tests pin the contract.
- `d60073b`  verdict-prompt rendering: `analyze_with_minimax` gains an OPTIONAL `pre_classifications: Optional[List[ClassificationResult]] = None` parameter. When supplied, the prompt renders a `CLASSIFIED SENTIMENT DATA` section (above the existing `MULTI-SOURCE SENTIMENT DATA` section) listing `title_hash + category + confidence + rationale` per headline; when None (the default, every existing caller's path), the prompt renders a placeholder text and is byte-identical to its pre-I.4.D shape. The verdict pipeline's existing path is unchanged. 9 integration tests pin the contract.
- `bc0a0a6`  env-flagged helpers: `_fetch_news_items_for_ticker(ticker)` and `_maybe_classify_news(ticker)`. The latter returns `None` when `ENABLE_NEWS_CLASSIFIER != '1'` (default), `[]` when the flag is on but the classifier is disabled / no items fetched / exception raised (fail-closed), or a list of `ClassificationResult` otherwise. Both helpers never raise. The verdict pipeline's failure modes are unchanged. 10 helper tests pin the contract.
- `557de73`  operator CLI: `python -m agent.tools.news_classify_cli --ticker TICKER | --input PATH [--dry-run] [--json] [--limit N]`. Runs without touching the verdict pipeline (lazy-imports `agent.fetch_news_items` only for `--ticker`); exits 0/1/2/3 with structured diagnostics. 21 CLI tests pin the contract.
- `099907d`  async-queue extension: `AsyncReviewQueue._Task` gains a frozen `pre_classifications: tuple = ()` field; `submit()` gains a `pre_classifications: Optional[List[ClassificationResult]] = None` kwarg; the worker inspects the reviewer's signature via `inspect.signature` and forwards the kwarg when supported, falling back to the original 3-arg shape when not (backwards-compatible with the existing lambda-reviewer test suite). The call sites at lines 1393/1599 of `agent.py` now compute `pre_classifications = _maybe_classify_news(ticker)` and forward it to both `queue_optional_ai_review` and the synchronous `analyze_with_minimax` fallback. **`ENABLE_NEWS_CLASSIFIER=1` now fires end-to-end through the momentum async path AND the synchronous fallback.** 6 async-queue tests pin the contract.

Net I.4.D slice delta: agent suite 213 → 259 (+46 across 5 commits: 36 module + 9 integration + 10 helper + 21 CLI + 6 async-queue). All defensive regressions clean: Python 380/380 PASS (no Python-engine changes); Node 394 pass / 4 skip / 0 fail (no Node changes); Client 40/40 PASS (no client changes); agent 259/259 PASS.

The I.4.D slice is the only plan-§13 explicit gap that previously had no implementation. With this slice, the I-series bounded-annotation surface is complete for `summarize` (I.2 + I.B) + `identify-missing-evidence` (conviction) + **`classify` (I.4.D)**. Remaining I.4 opportunities (E: periodic self-evaluation; G: per-ticker breakdown) are explicitly deferred per the I.4 deep-research doc and the plan-§13 contract (operator-supplied ground truth).

## Read order

0. **[2026-09-14-inheritance-i4d-handoff.md](2026-09-14-inheritance-i4d-handoff.md)** — the comprehensive handoff binder for the next session. Covers current state, what landed in this session, the user's repeated mantras (verbatim), senior-dev protocols, the vision, files NOT to touch, session-search anchors, and stopping criteria. **READ THIS FIRST.**
0a. **[2026-09-14-i4e-contract-health-done.md](2026-09-14-i4e-contract-health-done.md)** — the I.4.E bounded contract-health self-evaluation done-doc (the slice that closed "guard the guards"; 5 invariants + read-only CLI; agent suite grew 259 → 312).
0b. **[2026-09-14-j10-dedup-done.md](2026-09-14-j10-dedup-done.md)** — the J.10.DEDUP done-doc (capture-fingerprint dedup on the J.10 gate; the gate now counts unique observations per branch; duplicates surfaced for audit but do not inflate the verdict; python-engine narrow regression surface 364 → 404).
0c. **[2026-09-14-j10-freshness-done.md](2026-09-14-j10-freshness-done.md)** — the J.10.FRESHNESS done-doc (`--captures-since <DAYS>` filter + `captures_skipped_stale` report field; the gate now defends on three axes — bounded phase, unique observation, fresh evidence; python-engine narrow regression surface 404 → 434).
0d. **[2026-09-14-j10-min-threshold-done.md](2026-09-14-j10-min-threshold-done.md)** — the J.10.MIN_THRESHOLD done-doc (`--min-unique-per-branch <N>` threshold filter + `min_unique_per_branch` report field; the gate now defends on four axes; python-engine narrow regression surface 434 → 454).
0e. **[2026-09-14-j10-capture-summary-aggregate-done.md](2026-09-14-j10-capture-summary-aggregate-done.md)** — the J.10.CAPTURE_SUMMARY_AGGREGATE done-doc (per-day histogram + `captures_per_day` field + `## Captures per day` SUMMARY section; evidence velocity over time; python-engine narrow regression surface 454 → 474).
0f. **[2026-09-14-j10-write-atomic-done.md](2026-09-14-j10-write-atomic-done.md)** — the J.10.WRITE_ATOMIC done-doc (atomic + byte-identical JSON write for the gate's audit trail; mirrors the F5 `reconciliation_cli._write_output_atomic` discipline; python-engine narrow regression surface 474 → 487).
0g. **[2026-09-14-j10-capture-listing-done.md](2026-09-14-j10-capture-listing-done.md)** — the J.10.CAPTURE_LISTING done-doc (`--list-captures` CLI flag + `list_captures`/`format_listing` helpers + `i10-capture-listing-v1` schema; fast, side-effect-free audit tool; python-engine narrow regression surface 487 → 510).
0h. **[2026-09-14-j10-branch-histogram-done.md](2026-09-14-j10-branch-histogram-done.md)** — the J.10.BRANCH_HISTOGRAM done-doc (per-branch-per-day matrix + `branch_per_day` field + `## Captures per branch per day` SUMMARY section + `--show-branch-histogram` CLI flag; evidence density per branch per day; python-engine narrow regression surface 510 → 527).
0i. **[2026-09-14-i4e-cron-wiring-done.md](2026-09-14-i4e-cron-wiring-done.md)** — the I.4.E.CRON_WIRING done-doc (`contract_health_cron_tick` + hourly `schedule.every(1).hours.do` registration in `agent.py` + double try/except fire-and-forget guard + Telegram alert on violation; the I.4.E harness now self-policing; agent suite 312 → 325).
0j. **[2026-09-14-j10-summary-verify-done.md](2026-09-14-j10-summary-verify-done.md)** — the J.10.SUMMARY_VERIFY done-doc (`--verify-summary` CLI flag + `verify_summary`/`DiffKind`/`VerificationReport` helpers + byte-identical drift detection + `GENERATED_AT_DIFFER` (benign) vs `BYTES_DIFFER` (real) distinction + mutually-exclusive refusal with `--update-summary`; drift detection that never overwrites; J.10 surface 220 → 244).
0k. **[2026-09-14-j10-capture-oldest-newest-done.md](2026-09-14-j10-capture-oldest-newest-done.md)** — the J.10.CAPTURE_OLDEST_NEWEST done-doc (`oldest_newest_per_branch` + `format_recency_table` + `recency_by_branch` field + `## Captures recency per branch` SUMMARY section; per-branch timestamp range for stale-evidence + single-day-cluster + wide-span detection; first-occurrence-paths filter for dedup consistency; J.10 surface 244 → 272).
1. [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md): feature architecture, authority boundaries, before/after improvements and limitations.
2. [SYSTEM_CODE_ATLAS.md](SYSTEM_CODE_ATLAS.md): 171 top-level engine/agent Python modules plus gateway/dashboard source navigation, declarations, dependencies and tables (September14 regeneration; +1 module after the I.4.D slice: `routes_market_session.py` was added in the J.7-HARDENING commit, then `agent/news_classifier.py` in `c80e3fa`).
3. [NEXT_AGENT_PLAN.md](NEXT_AGENT_PLAN.md): implementation workstreams, acceptance checks, expected effects and documentation ritual.
4. [September 12 replay progress](2026-09-12-full-policy-replay-progress.md) and [Production inventory/CAS findings](2026-09-12-production-evidence-and-cas-findings.md).

## What is being handed over

Dev branch: `codex/production-correction-hedge-p0`. This handover adds the final prior-book replay correction and documentation in one new commit; existing commits are preserved, not squashed. Identify the handover commit with `git log -1 --oneline` immediately after it is created, or search the log for `finalize replay and comprehensive system handover` later.

| Commit | Increment |
|---|---|
| `5a565df` | Full-policy inputs, capture and public-thesis replay foundations |
| `e043276` | Archived evidence validation and immutable diagnostics |
| `e4661d7` | Full-policy connector, independent lifecycle and execution risk limits |
| `0b13ed5` | Verified public capture loading |
| `d99ddd9` | Offline full-policy CLI and immutable report output |
| `273fdd4` | Candidate input preservation and capture isolation |
| `3f627cc` | Causal advisory clocks, durable collection coverage and scheduler warning correction |
| `e548d24` | Full-policy held-out integration and conflicting quote rejection |
| `760c086` | Predeclared criteria, source-bound stress economics and close-ordered drawdown |
| `e1c6687` | Master-proven public futures/roll scope and exact delayed-execution boundaries |
| Final handover commit | Fresh prior-book support, regressions, system guide/atlas/plan and AGENTS ritual |

These are Dev changes. This handover does not push, merge, rebuild or deploy them. No partner message or broker order was sent. Production files were not edited. Check remote tracking before pushing: earlier conversational assumptions about remote state may be stale.

## Validation performed for this wrap-up

Final combined rerun: **171 Python tests passed, with the two warnings described below**. Dashboard **23 tests passed**, production build passed, changed Python/generator compilation passed, documentation links resolved, atlas regenerated and diff whitespace checks passed. These are scoped engineering checks, not a Production green light.

131 Python tests passed in the combined research/orchestrator set. Reproduce from Dev `python-engine`:

```powershell
.\winvenv\Scripts\python.exe -m pytest tests/test_partner_full_policy_replay.py tests/test_partner_qualification.py tests/test_partner_qualification_review.py tests/test_partner_research_capture.py tests/test_research_cli_qualification.py tests/test_intraday_spread_signal_artifact.py tests/test_intraday_spread_research.py tests/test_intraday_spread_replay.py tests/test_intraday_spread_holdout.py tests/test_intraday_spread_chronological.py tests/test_intraday_spread_archive_adapter.py tests/test_partner_orchestrator.py -q
```

Dashboard: 23 tests passed with `npm run test:unit`; `npm run build` passed from `node-gateway/client`. Existing warnings: Starlette async-generator lifespan deprecation in Python and an outdated Browserslist database during the build. No dependency updates were made to remove these warnings.

Additional scheduling/isolation suite: 40 tests passed after correcting an outdated test fixture to call the real ledger migration and using explicit UTF-8 source reads. Production accounting code was not changed for these test fixes. Command: `python -m pytest tests/test_scheduler_real_path_isolation.py tests/test_scheduler_telemetry.py tests/test_scheduler_closures_invoke.py tests/test_fno_isolation.py tests/test_paper_ledger_isolation.py -q` in the same environment. This run also emits an unawaited-coroutine warning from the scheduler-closure test path at scheduler_setup.py:594; investigate the fixture/runtime distinction before claiming warning-free scheduler acceptance.

This is not a rerun of the entire repository test suite, gateway/native database suite, broker integration or a live session. Gateway/agent code was not modified by this wrap-up. Full release acceptance remains a task before Production promotion. A successful offline replay test does not prove historical sample sufficiency or profit.

## Current outstanding limits

- Production public input archives were absent at the last read-only inventory; no complete real session replay was produced from that root.
- Dev now implements `FROZEN_COMPLETED_BAR_CUTOFF_V1`: tick/cutoff, public and chain request/receipt, construction and dispatch boundaries are distinct. It is not deployed or observed in Production.
- Dev now retains per-attempt public/candidate outcomes, requested/received chain tokens and conditional-protection inputs, and bounds advisory wait on archive writes. Timeout remains outcome-unknown because an in-flight worker thread cannot be killed; Production latency and retention still need observation.
- Public capture hashes prove supplied-file integrity, not uninterrupted sampling or independent authenticity.
- Full-policy outcomes now enter held-out aggregation through a verified deployed-evaluator report, manifest and same-observation cost artifact. Ordered drawdown and exact declared stress gates are implemented. Real cost calibration, contemporary entry-quality checks and adequate real-session coverage remain unfinished.
- CAS/session-phase correctness needs official-source-backed review across engine, gateway and research.
- Negative earlier performance and accounting discrepancies need forensic/reconciliation work.
- No actionable partner strategy was qualified by this work. No fixed tip-start date can be given.

## First next action

F correction source `e00874b`; immediate eleven-file stat/status review confirms clean Dev, matching source/guide/atlas/plan and independent review incorporated. Local only, not pushed/deployed. Next implementation: genuine G/C predeclared comparison protocol and evidence validation; F forensic/account/statement inputs remain unresolved, not closed by this inventory correction.

Latest whole-engine receipt (F provenance/cache/budget source): `.\winvenv\Scripts\python.exe -m pytest tests -q --junitxml=C:/Users/Urveesh/AppData/Local/Temp/sentinel-fg-provenance-baseline-20260913.xml` from Dev engine returns0: **2,703 passed/four skipped/23 existing deprecations,126.20s**. Supersedes previous whole-engine counts. Runtime/assertions frozen; F explanatory test docstring alone edited during run. Independent F review finds no correctness blocker with existing route-import deprecation visible. Not qualification, real reconciliation, deployment or actual backup compatibility.

F source/provenance correction: unknown equity tariff effective date restored with rates/version/as-of/options untouched; owning schemas/PKs, writers, settings and unsupported A1–A5 closure claims corrected. Eight-file acceptance150 passed with all warnings fatal6.48s; ten-file154 passed7.07s with one existing Starlette deprecation and ResourceWarning/unraisable warnings fatal. Fresh DB fixtures exercise real initializers and broker import; not deployed-data reconciliation. Full engine rerun in progress; source frozen. Independent final review pending. See F/G correction plan; local only, no Production/remote mutation.

Approval-budget source commit `2cbe1a3`; immediate seven-file stat/status review confirms clean Dev and matching guide/atlas/plan. Independent final bridge review passes 65 tests with warnings fatal, no blocker. Local only, not pushed/deployed; required genuine evidence validation remains open.

Approval-budget/validity follow-up: twelve-file F/G suite **180 passed**, no warnings, 6.60s, current Dev winvenv with `-q -W error`. Required predeclared amount/DD/expiry, type/finite bounds, original half-open validity window, stale/legacy reads, exact expiry, whitespace signer and malformed historical signature regressions pass. No schema/default/order/transport changes. `approval_usable=False` remains explicit until genuine frozen held-out/account/F/D evidence is validated. Source commit pending; no push/deployment. Next: actual comparison/evidence validation and bounded F provenance/schema corrections, not a declaration of full G acceptance.

Exit-cache source commit `dd60b0c`; immediate seven-file commit/status review confirms clean Dev and matching documentation. Next correction is approval budget/evidence/expiry validation; F evidence corrections and faithful range comparison remain open. Local only, not pushed/deployed.

Exit-cache integrity follow-up: ten-file proactive/G suite **137 passed**, warnings fatal, 5.99s, current Dev winvenv. Retained v3 companion manifests bind full effective proposal/clock/cost/bar/evaluator identity; the result table retains its previous four columns and all legacy rows. Compatible concurrent retries remain idempotent; conflicting reuse fails. Old four-value writer shape tested on an isolated database, not actual deployed-data compatibility. No Production ops/remote promotion. See F/G correction plan for exact command and remaining approval/range/F evidence work.

Trailing-composition source commit `5bede72`; immediate seven-file stat/status review confirms clean Dev and matching guide/atlas/plan. Local only; no Production or remote promotion. Next implementation: separate exit-cache full proposal/clock/implementation identity, then remaining approval-validation and F evidence corrections.

Trailing-composition follow-up: root ten-file proactive/G command with `-q -W error` passes **121 tests**, no warnings, 5.53s; Terra independently approves causal entry/limit/confirmation/exit dispatch and retained primary-run immutability. Full current engine `.\winvenv\Scripts\python.exe -m pytest tests -q --junitxml=C:/Users/Urveesh/AppData/Local/Temp/sentinel-fg-trailing-baseline-20260913.xml` from Dev `python-engine` returns0: **2,656 passed/four skipped/23 existing Starlette-httpx deprecations**, 124.91s, source frozen during run. This supersedes earlier whole-engine counts and includes the parallel F/G changes plus current fixes; it does not validate unsupported strategy/governance claims. Exact scoped command and remaining exit-cache identity/bridge approval/range/F evidence gaps: `2026-09-13-fg-independent-correction-plan.md`.

Independent-review terminal-state source commit `13fb426`; immediate seven-file stat/status confirms clean Dev and matching documentation, local only. Remaining audit corrections are explicit in the F/G correction plan; terminal-state acceptance does not accept the entire governance bridge or strategy basket.

User-requested independent F/G audit found concrete bridge terminal-state and trailing-dispatch defects plus unsupported F provenance/schema/closure claims. First atomic bridge correction passes **81 tests** in the seven-file F/G group with `-q -W error`, 1.63s, Dev engine winvenv; six new regressions cover terminal amendment, reverse transition, concurrent first decisions and backdated append clocks. Full approval validation/trailing composition/F evidence corrections remain required; see `2026-09-13-fg-independent-correction-plan.md`. No live permission inferred.

Optional annotation validity source commit `59e915a`; immediate seven-file stat/status review confirms clean Dev and matching guide/atlas/plan, local only. Final focused Windows validity tests 14 passed with all warnings fatal in 1.14s.

I validity slice: `2026-09-13-optional-ai-validity-plan.md`; READY/CACHED no longer outlive original/shortened validity or cache TTL, exact-deadline results discarded, nested signal inputs snapshotted. Current isolated agent suite **98 passed**, warnings fatal, 2.10s: `docker run --rm --pull=never --network none --entrypoint python --mount type=bind,source=C:\Users\Urveesh\Desktop\trading-sentinel\agent,target=/app,readonly trading-sentinel-agent-test:latest -m pytest tests -q -p no:cacheprovider -W error`. No credentials/Production mounts, all helpers removed automatically. This is not complete I provenance/news usefulness. F/G are being independently audited at user request; do not overwrite the other agent's implementation.

Refreshed target/default review: [September 13 release target review](2026-09-13-release-target-review.md). Dev merge `7150ac7` non-destructively reconciles target `954e25a`; pre/post tree identical, clean status and target ancestor verified. The historical triple-dot inflation is resolved without source changes or force push. Docker/Compose/ledger migration code match the refreshed target. Partner delivery defaults are enabled in both versions: explicitly verify effective passive rollout switches, never claim disabled-by-default. Local only, not pushed/deployed.

Latest whole-engine receipt on Dev `0f3a2a0`: `.\winvenv\Scripts\python.exe -m pytest tests -q --junitxml=C:/Users/Urveesh/AppData/Local/Temp/sentinel-d-final-baseline-20260913.xml` from `python-engine`: **2,569 passed/four skipped/23 existing deprecations, 121.31s**, exit0. Supersedes earlier whole-engine count; not deployment or strategy qualification.

Review the complete Dev release diff/defaults and prepare the GitHub PR; resolve actual authorized quiescence/backup/restore and previous-code compatibility using the consistent-backup runbook. Production application containers were observed stopped, with no implicit restart; user was asked whether deliberate. C's boundaries and baseline/resource fixes are tested in Dev. Preserve the working CLI and immutable v1/v2/v3 artifacts; do not infer deployment or qualification.

## September 13 backup/rollback safety verification

Source commit `cd92830`; immediate post-commit stat/status review confirms the eight-file tool/runbook slice and clean Dev worktree. Local only, not pushed or deployed.

`2026-09-13-consistent-backup-plan.md` and `consistent-data-backup-runbook.md` define full-tree/WAL capture, explicit exclusive maintenance ownership, no operational deletion and rollback that preserves newer history. Offline `scripts/verify_data_backup.py` verifies exact retained inventory/hash and SQLite integrity in scratch, never claims live consistency. Root reviewed Terra's implementation and corrected directory-only iteration, source-enumeration bounds/errors, parent case aliases and weak/optional test setup. Independent Luna audit inventories stores/retention/migration hazards incorporated in runbook.

Final Windows command from `python-engine`: `.\winvenv\Scripts\python.exe -m pytest tests/test_data_backup_verification.py tests/test_deployment_verification.py tests/test_performance.py tests/test_partner_collection_attempts.py tests/test_research_leg_subscriptions.py tests/test_partner_research_capture.py -q -W error`: **117 passed, one symlink-privilege skip, no warnings**, 5.01s. Backup/deployment subset: 29 passed/one skip. WAL source connection remains open through capture; fixture byte snapshot confirms no source mutation and recovered ledger row. Missing WAL, matching corrupt SQLite, tampering, traversal/Windows aliases, hardlinks/devices, duplicate members/root, bounded expansion/enumeration, changing source/archive and receipt overwrite have negative tests. Receipt overwrite is not hidden by optional symlink skip.

Documented helper commands were checked with dummy data, cached Python3.11-slim and Alpine images, `--pull=never --network none`, no Production volume: inventory → Alpine `tar -C /source -cf /backup/data.tar .` → verifier all return exit0. Retained fixture/receipt: `C:/Users/Urveesh/AppData/Local/Temp/sentinel-d-backup-native-20260913`. This proves CLI/native-tar compatibility, not an actual Production restore. The existing engine image lacks pytest; no dependencies were installed into it, and native command smoke replaced that unavailable cross-platform test environment. Atlas regeneration unchanged at 155 modules, compilation and diff check pass.

Read-only Docker snapshot: actual `/data` volume `production_trading-sentinel_trading_data`; engine/gateway RW, agent RO; all three stopped exit137, OOMKilled=false around 01:01 UTC. Autoheal/nginx/ngrok run. No root stop/restart or Production edit occurred. This state is not a quiescence/maintenance receipt. Actual backup, isolated restore on actual data, old/new complete compatibility, PR/release and real market-session evidence remain outstanding.

## September 13 resource ownership verification

Source commit `93ce675`; post-commit behavior/documentation consistency checked with clean Dev status. Local only, not pushed/deployed.

`2026-09-13-resource-clean-release-plan.md`: native Node 20 Alpine gateway `./node_modules/.bin/jest --runInBand --detectOpenHandles` passes **324 tests/four skipped** (25 suites passed/one skipped) in 16.927s and returns exit 0 naturally, with no detected open handles. Networking was disconnected after npm ci; current Dev source was recopied before acceptance. Focused token/dead-letter tests: 15 passed, natural exit. Original-code negative controls: fetch-rejection cleanup fails with one remaining timer; stalled-body regression fails by timeout. Neither working source nor Production was reverted for these controls; only a scratch container copy was replaced. Logs retained in the user Temp directory as `sentinel-d-resource-gateway-20260913.log`, `sentinel-d-timer-negative-20260913.log`, and `sentinel-d-body-negative-20260913.log`. Scratch container and original-source temp helper were removed; no operational volume was attached/deleted.

Python: Terra isolates `test_option_lookup`'s manual loop; root converts it to pytest-managed async. Original four-file instrument/scanner/full-policy/multisession command with `-W error`: **32 passed**, no warnings, 3.41s. Broader 15-file research/qualification/archive/orchestrator group with `-W error::ResourceWarning -W error::pytest.PytestUnraisableExceptionWarning`: **181 passed**, one existing Starlette deprecation, 7.83s. No warning suppression or global loop fixture added. Earlier full Python baseline remains 2,545 passed/three skips; only the equivalent test loop changes after that whole-suite run. Changed JS syntax checks/Python compilation, atlas regeneration (unchanged 155 modules) and diff check pass. This is TESTED_DEV; D release/real evidence still incomplete.

## September 13 D acceptance baseline

Implementation commit `f7e33cb` restores the full acceptance baseline. Post-commit source/docs diff and clean Dev status were checked. Atlas regeneration remains identical at 155 modules. This is local Dev only, not pushed/released.

Plan/evidence: `2026-09-13-release-baseline-plan.md`. Full Dev engine command: `.\winvenv\Scripts\python.exe -m pytest tests -q --junitxml=C:/Users/Urveesh/AppData/Local/Temp/sentinel-d-baseline-20260913.xml` from `python-engine`: **2,545 passed, three skipped, 23 existing Starlette/httpx deprecations in 126.27 seconds**. This supersedes the earlier 17-failure baseline. No tests were excluded or marked xfail to hide failures.

The corrected fixture/source-guard/default group passes 148 tests (one skip, one existing Starlette warning). Migration regression preserves legacy rows, exercises repeat initialization and retains new close provenance. Momentum's helper mirrors the migrated column because both sync and async tests call it; division/audit fixtures call the real migration. Scheduler/isolation passes 41 tests with RuntimeWarning fatal (one existing Starlette deprecation). Dashboard passes 25 unit tests and Vite build (existing Browserslist warning); agent passes 91 tests in the existing test image with networking disabled and current Dev source mounted read-only. Runtime accounting, flags, clocks and transport authority did not change.

Gateway: **318 passed/four skipped** (25 suites passed/one skipped), 17.739 seconds, temporary Node 20 Alpine native-SQLite environment. Dependency installation uses no repository `.env` or persistent volumes; the acceptance rerun disconnects networking after installation. The existing script uses forceExit and detects two open handles: token-restore timer on fetch rejection and fake-token Telegram polling in alert-dead-letter tests. Log: `C:/Users/Urveesh/AppData/Local/Temp/sentinel-d-gateway-20260913.log`. The temporary container was removed after preserving its log, with no operational volumes involved. No actual partner message or broker order was requested or submitted. The Windows combined all-warning-fatal socket investigation is still pending. No Production edits, push, merge or deployment occurred.

## A/B implementation verification

- Focused Python acceptance: 185 tests passed across decision clocks, collection attempts, chain/scanner, captures, qualification/replay, orchestrator, archive readiness and authenticated hedge routes. The 64 pure-path tests passed with all warnings treated as errors; the integration group retains one pre-existing Starlette lifespan deprecation warning.
- Scheduler/isolation acceptance: 41 tests passed with `RuntimeWarning` treated as an error. The previously documented unawaited `_run_penny_edge_scan_safe` coroutine warning is fixed; registration now checks for a running event loop before constructing the coroutine.
- Dashboard: 25 unit tests passed and the Vite production build passed. The existing outdated Browserslist database warning remains.
- Gateway: all 317 tests passed (4 skipped) in a clean Node 20 Alpine container; the focused updated proxy contract passed 15 tests. Existing forced-exit/open-handle and Telegram-library warnings remain. Agent: 91 tests passed in the existing Production agent image with networking disabled.
- Latest full Python repository rerun after the hardened C economics slice: 2,514 passed, 3 skipped and the same 17 failures, with 23 deprecation warnings and no unawaited-coroutine warning. The failures were outside the changed path: legacy test-created `bankroll_ledger` schemas omit `origin_ref`; the declared `PARTNER_BOT_ENABLED` default is already `True` while an older test expects `False`; several Windows source-inspection tests use CP1252 instead of UTF-8; and affected momentum-paper assertions cascade from the legacy ledger fixture. The 17 failures still prevent `RELEASE_VALIDATED` status even though the focused slices are green.
- Production remained read-only. No container was started, no message/order was sent, and no qualification was registered.

## C replay-fidelity verification

- Source/execution-boundary acceptance: v3 futures scope is independently proven against raw/canonical dated master evidence, including the complete front/roll expiry selection. Legacy/caller-supplied inputs cannot claim verified held-out provenance. The unmocked multi-session fixture now uses retained public captures rather than caller price dictionaries.
- Exact entry/management instants, excluded same-day option expiry, fill-timestamp embedded cancellation, delayed public-age checks, liquidity/quantity/cost-inclusive reward gates, unrelated archive packets and nonnegative gross-notional slippage have focused regressions. Missing, partial and late exits preserve unresolved exposure. Finalized quote segments require manifest integrity.
- The expanded focused group passes 143 tests, including rejection of decision bars not bound to a supplied capture and a forged scope that omits the actual front future. The final broad C/research/orchestrator group passes 185 tests. The combined warning-fatal run exposes an unclosed Windows asyncio socket during test-group transitions; isolated full-policy/multisession warning-fatal acceptance passes 15 tests. This warning is not silently suppressed and requires baseline investigation in D. Follow-up subagent review attempts failed on account usage limits; the earlier read-only findings were incorporated and locally checked.
- Source-final repository comparison: 2,526 passed, 3 skipped, the same 17 documented failures and 23 warnings in 122.40 seconds. The final additional decision-frame negative test passes in the 143/185-test groups. This is no new source-path regression, not release validation; the baseline failures and remaining gateway/dashboard/agent acceptance must be addressed in D.

- The unmocked two-session fixture uses the real deployed evaluator, verified raw/canonical contract master, hashed raw quote packets, archive adapter, chronological replay and held-out aggregator. It produces one finite costed close and one unresolved accepted entry; neither result can grant qualification, delivery or order authority.
- Distinct valid same-leg packets at one receipt are now explicit conflicts independent of input order. Exact duplicate retries remain idempotent, and a relevant conflict produces `decision_book_conflict` rather than a conveniently selected book.
- Verified full-policy reports can enter held-out review through a strict adapter. Report/manifest tampering, simplified evaluators, conflicting states and malformed identities are rejected.
- Changed C acceptance: 28 tests passed warning-free. The broader full-policy/research/qualification/archive/orchestrator group passed 139 tests with one pre-existing Starlette async-generator lifespan deprecation warning.
- Full-policy reports now always retain a fingerprinted baseline plus caller-declared fee/slippage scenarios calculated from identical observations. Held-out aggregation revalidates full nested artifacts/source identities, sorts realised outcomes by timezone-aware close clocks, retains individual economics and computes sequential drawdown. Qualification review requires a policy/profile-bound immutable criteria manifest frozen before holdout, exact stress coordinates, unique outcome identities and matching non-closed states; legacy evidence remains readable but receives blockers. After independent invariant/test audits, the expanded focused group passes 61 tests warning-free and the broader group passes 151 tests with the same Starlette warning.

## User-facing clarity

The system is better at preserving and testing what it actually observed and proposed. It is less likely to manufacture a historical fill or hide a missing exit in research. Those are prerequisites for finding a real edge, not proof that an edge has been found. The partner's saved intraday profile is a setup input, while qualification and Telegram delivery are separate checks.

## Commit ritual

Before the next implementation: update the plan slice. With each commit: update the guide/atlas/plan and verification evidence. After each commit: verify the actual diff and documentation agree. Instructions are also in Dev AGENTS.md so the ritual survives this conversation.

## September 20 AI/readiness deployment checklist

- [x] Production inspected read-only; no Production source/config/database edit.
- [x] Confirm MiniMax, Telegram bot and partner chat credentials are present
  without printing their values.
- [x] Explain 0/7 from persistent evidence: no gate rows, no advanced shadow
  evaluations, no reconciled partner positions; only 2026-09-17 produced manual
  advisory ideas.
- [x] Render Dev Compose and confirm AI flags on, safe AI policies selected,
  manual advisory on, advanced shadow on, advanced delivery off.
- [x] Add idempotent, genuine-input-only system staging receipt.
- [x] Correct E.1 diagnostic schema drift and the false coupling between
  advanced hedge 0/7 and manual-advisory dispatch.
- [x] E.1 diagnostic suite: 27 passed with warnings fatal, 1.37 seconds.
- [x] Full Python engine rerun: 4,122 passed, four skipped, 46 existing
  deprecation warnings, 218.99 seconds. A first run exposed a test-only
  microsecond future-clock race in two F&O quote fixtures; binding the fixture
  quote to the test's declared `now` made the acceptance deterministic without
  changing runtime valuation behavior.
- [x] Agent image suite: 357 passed, 3.82 seconds, network disabled.
- [x] Agent enabled-flag import smoke confirms async review/usefulness true and
  proceed/advisory policies. Python-engine Compose run confirms manual advice,
  hedge parent and shadow flags true with Phase-2/3 live delivery false.
- [x] Dev `agent` and `python-engine` images build successfully. The Python
  Dockerfile retains one existing `FromAsCasing` warning.
- [x] Focused readiness/Phase-2/Phase-3 suite: 59 passed, one existing Starlette
  deprecation warning, 4.39 seconds.
- [x] Implementation/docs commit `1a6e0d9` pushed to
  `origin/codex/production-correction-hedge-p0`. The task diff is committed;
  two pre-existing unstaged generated session-fixture timestamp changes remain
  intentionally untouched.
- [ ] Merge/deploy through GitHub; recreate affected services and verify release
  identity. Never copy or edit Production directly.
- [ ] Confirm `agent`, `node-gateway`, `python-engine`, nginx and autoheal are
  healthy. Current read-only observation has the three application containers
  stopped (exit 137, not OOM-killed) and nginx restarting.
- [ ] During a logged-in trading session, confirm optional-AI status receipts,
  partner input state, advanced shadow evaluations and one staging receipt only
  when a fresh reconciled position and chain were genuinely processed.
- [ ] Record manual live-chain/sample-review evidence separately; do not infer
  it from uptime or automatically enable Phase-2/3 delivery.

## 2026-09-20 exact release-range receipt

- [x] `--base-ref` drives exact `base..HEAD` commit selection rather than only
  changing the rendered label.
- [x] Both endpoints are captured as SHAs; requested/resolved ranges and ahead
  count are visible in the generated notes.
- [x] Invalid or uninspectable bases exit 2 without emitting or writing notes.
- [x] No-base diagnostic behavior remains capped at the latest 30 commits.
- [x] 31 warning-fatal release-note tests pass, including 31 post-base commits
  and the valid base-equals-HEAD case.
- [x] A live Dev generation against `origin/evolve/smart-strategies` matched
  `git rev-list --count` at 31 commits before this correction was committed.
- [x] Release handoff generated from source head `2766b00`: resolved range and
  count include the correction (32 commits). Its final docs-only commit is
  intentionally identified for one last regeneration before PR creation.
- [ ] Reviewer still owns PR approval/merge, backup/restore and deployment.
- [x] Production remained read-only and untouched.
- [x] Broker-statement text output is cp1252-safe (`INR`); reconciliation
  amounts, statuses and exit codes are unchanged.
- [x] Complete scripts suite: 225 passed with warnings fatal (20.63 seconds).

## 2026-09-20 deterministic session-golden receipt

- [x] Unchanged 2,355-vector payload preserves `generated_at_utc` and is
  byte-identical across consecutive generations.
- [x] Semantic payload changes cannot reuse the prior provenance timestamp.
- [x] Python and Node copies are written from one canonical newline-terminated
  UTF-8 string; already-matching files are not rewritten.
- [x] Python focused suite: 7 passed with warnings fatal (1.95 seconds),
  including raw-byte CRLF normalization on Windows.
- [x] Node session mirror: 43 passed with natural exit (1.56 seconds); one
  expected offline holiday-fetch warning was logged.
- [x] Existing timestamp-only local fixture changes remain unstaged. Production
  was not read from, written to or restarted.


## SN92–SN100 research (Nov 13, 2026; Dev only, research only)

- **Problem:** the owner asked for the other agent's SN92–SN100 proposal and component review to be built and tested against SN Gold v5 at every wallet, cap and start.
- **Files:** `docs/research/fno/2026-11-13-sn92/` (`PLAN.md`, `common.py`, `sn92.py`–`sn100.py`, `levers.py`, `README.md`, `results-*.json`, `logs/`).
  - `common.py` adds a shared-account day player (Gold priority, companion sold at the bid when Gold signals) on top of the SN51 lab.
  - It reproduces Gold v5 exactly at every wallet.
- **Data:** the sealed 1-minute caches, plus the 15-minute NIFTY 50 stock bars already on disk (Kite snapshot Jan–Jul 2026, Production export Aug–Nov 2026), India VIX, and SN10's expiry 10-second days. No download, no broker call.
- **Result:** no change to Gold.
  - Every empty-day companion (drift calls, failed breakouts, priced straddles / iron flies, NIFTY 50 components, futures volume, expiry mornings) is NOT PROVEN held out.
  - Gold sizing variants do not survive +₹400 / 1-minute-late.
  - Adding the companions to Gold's account cuts the ₹30k growth result by ₹2.2–5.3 lakh.
  - One forward-watch item: SN95-L (10:00 cheap straddle on Gold-free days), frozen in the README.
- **Verification:**
  - harness parity with v5 (all wallets);
  - plan and scripts frozen at `b4295b1c` before any scoring run;
  - each scorer refuses to run twice;
  - a smoke test on six sessions before freezing.
- **Configuration / migration / runtime:** none. Production unchanged (`82b08371`, SN Gold v5 paper, ₹30k). Pushed to the Dev branch; nothing deployed.
- **Next:** SN Gold v5 forward check (`docs/research/fno/sn-gold/FORWARD_V5.md`). Owner levers: start amount, `SN_GOLD_STEP_TRIGGER=0.5`. New information sources only on the owner's word.


## SN101–SN120 research (Nov 13, 2026; Dev only, research only)

- **Problem:** the owner asked for the other agent's SN101–SN110, then SN111–SN120, tested correctly.
- **Folders:** `docs/research/fno/2026-11-13-sn101` (phase A), `…-sn111` (phase B), `…-sn116` (phase C). Each has a `PLAN.md` frozen before scoring, its scripts, `README.md` and `results-*.json`.
  - Freezes `728f15f8`, `a45b401d`, `2a3683bd`; results `24e769bc`, `21f2bba8` and the commit adding this section.
  - They import the SN92 harness (Gold v5 parity asserted) and never edit frozen code.
- **Data:**
  - sealed 1-minute caches;
  - Production's forward-panel quote archive and paper-position replay (`sentinel-operations/.../exports/20261112T103005Z`, read in place, SHA-256 checked against its manifest, Nov 12 excluded as unsealed);
  - N012's Round 36 SENSEX panel (hash-checked);
  - the 15-minute stock bars.
  - No download, broker call or Production access.
- **Corrections after scoring, kept on record:** SN103 and SN109 now require fresh exit quotes (v1 files kept); SN106 had a print crash.
- **Results:**
  - no Gold v6, and no change to Gold;
  - the straddle signal is real (p = 0.002) but thin;
  - costs are realistic (real quotes, paper fills);
  - extra capital earns ~27× more in Gold than in a companion;
  - Gold beats all 400 random-entry Golds;
  - real money without refills survived every monthly start, but can halve in a bad first year.
- **Configuration / migration / runtime:** none. Production unchanged (`82b08371`, SN Gold v5 paper, ₹30k). Pushed to the Dev branch only.
- **Next:**
  - Gold v5 forward check;
  - the SN95-L forward watch, scored offline from the quote archive at ≥ 20 signals;
  - owner levers (start, `SN_GOLD_STEP_TRIGGER=0.5`, cap) only on the owner's word.


## SN121–SN130 research (Nov 13, 2026; Dev only, research only)

- **Folder:** `docs/research/fno/2026-11-13-sn121`, plan frozen `cecf2f8a`.
- **Data:**
  - the minute caches;
  - Production's quote archive;
  - the frozen Nov 4 partner extract (`docs/research/partner/2026-11-04-assistance-review/_local`, SHA-256 checked). Results carry shapes and ratios only, no partner rupee totals.
- **Results:**
  - no gap-day strategy passed;
  - running every candidate every gap day loses ₹17.6 lakh in four years;
  - the partner's entries hold a 1-minute edge, but they over-trade after the day's peak;
  - a 30% give-back stop on their own sequence cuts their 7-day loss by ~71%.
  - New forward watch SN126-L (hot-day big bursts).
- **Proposed for the partner coach, not built:** give-back alert, friction counter, edge clock. Messages only; it needs the owner's word and a normal Dev → PR → deploy.
- **Configuration / migration / runtime:** none. Production unchanged.


## Partner give-back stop (SN121 finding, Nov 13, 2026; Dev, not deployed)

- **What:** while the day is still profitable, the partner gets a STOP sticker, a larger bold "Stop for today and keep your profit" headline, then the full alert with the same headline and the P&L explanation. At zero or below, the watch sends the existing "🛑 Stop for today." message.
  - **When:** once the day has been up at least 5% of the day's cash and has then given back 30% of its best. The day's value is booked trades plus open trades at their displayed bids.
  - **Plain words:** once you're up ₹1,250 on ₹25k, don't give back more than about a third of your best.
  - **Repeats:** told again only after a new best at least 20% higher.
  - **Scope:** messages only; the partner decides; it never trades.
- **Why:** SN121 (`docs/research/fno/2026-11-13-sn121`). On the partner's 7 recorded sessions:
  - the day's best was ≥ +20% of ₹25k on 5 days, but only 3 ended green, after a median of 22 more trades;
  - stopping at a 30% give-back cut the 7-day loss by ~71%.
- **Code:**
  - `partner_profit_protection.giveback_stop` / `giveback_stop_text`;
  - `partner_watch._giveback_item` (tick step 4);
  - `_b_day` rebuilds it at send time and drops it if the day has recovered above the line.
  - It replaces the N04-B give-back steps for the same best. The N07 profit floor is unchanged.
- **Settings:** `PARTNER_WATCH_GIVEBACK_STOP_ENABLED` (True), `PARTNER_WATCH_GIVEBACK_ARM` (0.05), `PARTNER_WATCH_GIVEBACK_STOP` (0.30). Rollback: `PARTNER_WATCH_GIVEBACK_STOP_ENABLED=false`. No migration.
- **Tests:**
  - `tests/test_partner_giveback_stop.py` (8);
  - the N04-B step test now runs with the stop off;
  - partner suites 181 passed;
  - full engine suite at commit time (see the commit message).
- **Status:** Dev, pushed. Deployment after market hours on the owner's word.


## SN131–SN150 Smart Sentinel research (Nov 13, 2026; Dev only, research only)

- **Folders:** `docs/research/fno/2026-11-13-sn131` (phase D, freeze `1df2dd70`) and `…-sn141` (phase E, freeze `f63a658e`).
- **Engine:** `sm.py`. A minute dataset (234,472 rows, 44 features, executable CE / PE labels), quarterly walk-forward LightGBM, a policy simulator.
- **Environment:** research venv `C:\Users\Urveesh\sentinel-ml-venv`. It is outside the repo and reuses the engine's site-packages through a `.pth`. `winvenv` is unchanged.
- **Result:** no learned policy passes. The learners choose not to trade gap days; their trades are no better than random or a shuffled-label model.
- **Resource asks, for the owner:**
  - live full-chain tick recorder;
  - NIFTY 2019 – 2022 history (probe first);
  - small real broker fills.
- **Configuration / migration / runtime:** none.


## SN151–SN160 hot-day research (Nov 13, 2026; Dev only, research only)

- **Folder:** `docs/research/fno/2026-11-13-sn151` (freeze `5f42b20e`).
- **Result:** no new gap-day strategy passes.
  - The 10:00 hot-day straddle (SN95-L) and hot-day bursts (SN126-L) stay forward watches.
  - Their combined sleeve made +₹19,794 in four years, with intervals that include zero.
- **Configuration / migration / runtime:** none. Production unchanged.


## TR01 live tick recorder (Nov 13, 2026; Dev, for deploy on the owner's word that evening)

- **Problem:** the minute archive (`research_quote_collector`) keeps one REST snapshot a minute of ~11 strikes. Gap-day research (SN121–SN160) could not see what a scalper sees: every change of the whole near-the-money chain. Owner, Nov 13: "the system records those things anything and everything that you want … deploy it in production right now".
- **Module:** `python-engine/tick_recorder.py`, one Kite websocket connection on the owner's key in `full` mode (price, volumes, OI, 5 bids and 5 asks).
  - **Instruments:** NIFTY 50, SENSEX and INDIA VIX; each index's front and next future; options on the nearest 3 expiries, 20 strikes either side of the front future, CE and PE (~500 instruments). The window widens when the future moves half a window and never narrows. Cap 2,900 (Kite allows 3,000).
  - **Files:** `/data/research/ticks/<day>/`:
    - `chunk-<HHMMSS>-<n>.bin.xz`: 60-second xz chunks of `>qH` (receipt ns, length) + Kite's packet bytes, grouped by instrument;
    - `instruments.jsonl`, `events.jsonl` (connects, drops, refusals, limits: gaps are explicit);
    - `manifest.json` (sha256, records, first/last receipt per chunk). `read_chunk()` / `decode_packet()` decode them.
  - **Limits:** 600 MiB a day and 12 GiB in all (recording stops with an event and one owner line; nothing is deleted to make room); day folders older than 35 days are removed. The `/data` disk lives on the PC's C: drive (52 GB free on Nov 13).
  - **Runs:** 09:00–15:41 IST on trading days with a token set today, started by the scheduler job `tick_recorder_ensure` (every minute 09:00–15:59, second 40). A drop reconnects (1 s doubling to 60 s), a new login reconnects with the new token, a 401/403 waits 15 minutes and tells the owner once.
  - **Never:** an order, a REST call (no share of the quote budget), or an input to any trading decision. The token is never logged. Kite's text frames (the owner's order updates) are counted, never stored.
  - **Owner line after the close:** "📼 Tick recorder <day>: N contracts, N price changes, N MB, live N min".
- **Config:** `TICK_RECORDER_ENABLED` (default on), `_URL`, `_PATH`, `_EXPIRIES` 3, `_STRIKES` 20, `_CHUNK_SEC` 60, `_DAY_MAX_BYTES` 600 MiB, `_TOTAL_MAX_BYTES` 12 GiB, `_RETENTION_DAYS` 35, `_DAILY_NOTE`. No migration; no stored data changes.
- **Size estimate:** simulated 500-instrument stream, ~40 bytes a record compressed. At 350 changes a second that is ~320 MB a day. The first real day sets the true figure.
- **Tests:** full engine suite 6,406 passed, 4 skipped (exit 0, 11 min 24 s). `tests/test_tick_recorder.py` (13, incl. a contract book ready late): packet layout, frames, chunk round trip with sha256, limits and pruning, universe widening and cap, a whole session, a drop, a new login, a refusal, the day limit, the scheduler gate. The golden job lists (`main_surface_golden.json`, `add_job_census_golden.json`) each gain only `tick_recorder_ensure`; its handler carries the calendar-gate marker (the gate is in `ensure_tick`).
- **Rollback:** set `TICK_RECORDER_ENABLED=false` in Production `.env` and recreate python-engine, or revert the commit. Deleting `/data/research/ticks` removes all recorded data (the owner's call).
- **Acceptance on the first trading day (Mon Nov 16):** `events.jsonl` shows `connected` before 09:15, chunks every minute, the owner line after 15:41, and no `tick_recorder_*` errors in the engine log. Also check the day's MB against the limits.
- **Remaining work:** measure the real size and tick rate on Nov 16 and re-set the limits; then the first tick-level studies (spreads across the chain, sub-minute moves on hot days).

## Production deployed at 826f0727 (Nov 13, 2026, after the close; PR #138)

- **Owner's word:** "directly commit and put the changes … and the partner changes altogether and deploy it in production right now".
- **Contents:** partner give-back stop (`cba0519d`), TR01 live tick recorder (`64ac1f15`), SN92–SN160 research docs.
- **Steps:**
  - Production fast-forwarded `82b08371..826f0727`.
  - No backup: routine code deploy, no stored data changes (owner's Nov 12 rule).
  - autoheal stopped; python-engine, node-gateway and agent built one at a time with `SENTINEL_RELEASE_SHA` / `SENTINEL_BUILD_UTC` (2026-11-13T11:03:25Z), then force-recreated. nginx restarted; autoheal started.
- **Verified:**
  - `scripts/verify_deployment.py` exit 0 (receipt `%USERPROFILE%\sentinel-operations\release-receipts\826f0727….json`).
  - All containers healthy.
  - Engine log shows job `_run_tick_recorder_ensure_safe` added.
  - In the container: `TICK_RECORDER_ENABLED=True`, `PARTNER_WATCH_GIVEBACK_STOP_ENABLED=True`, websockets 12.0.
  - Only two transient Telegram `getUpdates` ConnectError warnings.
- **Not yet proven:** the recorder's first live session is Mon Nov 16 (acceptance checks in the TR01 section). The give-back stop speaks only on a partner day that peaks and gives back.

## SN161–SN185 daily-wage research (Nov 13, 2026 night; Dev only, research only)

- **Folder:** `docs/research/fno/2026-11-13-sn161`. Plan frozen at `8d91837d`; results at `0be4c0cb`, `777b1182`, `b38b606c` and `73af1f1b`.
- **Result:** no daily-wage strategy passes the frozen TEST (the latest 5%, 2026-08-20 … 10-28). Gold v5 stays the profit engine; the volatility forecast SN171 joins the forward watches.
- **Salary account (SN177):** to pay a fixed daily wage from Gold v5, an account needs about ₹3.15 lakh (₹750 a session) or ₹8.45 lakh (₹1,500).
- **Post-score fixes, disclosed:**
  - `p4.gold` default changed to development days; SN177–SN180 rerun, v1 files kept.
  - SN182's export path updated after the forward panel rotated its export folder.
- **Environment:** research venv `C:\Users\Urveesh\sentinel-ml-venv` (LightGBM).
- **Configuration / migration / runtime:** none. Production unchanged (`826f0727`).

## SN186–SN200 empty-day leg research and the resume point (Nov 13–14, 2026; Dev only, research only)

- **Folder:** `docs/research/fno/2026-11-13-sn186` (plan `4462f86f`, results `1f60f9df`, `5deb4c7f`, `d08e02fd`).
- **Result:** no extra leg for Gold's empty days qualifies.
  - Rules, fixed ₹1,000 / ₹1,500 targets, sellers, LightGBM and LSTM (PyTorch CPU in the research venv) all fail held out.
  - The SN95-L / SN171 volatility watches failed the unseen NIFTY Apr–Dec 2022 exam (SN196).
- **Data:** NIFTY Apr–Dec 2022 sealed read-only from the Breeze history database into `…/sn186/_local` (SN195); now seen.
- **Resume point:** `docs/SN_STRATEGY_HISTORY.md` section 1 (current state, data inventory) and its last section (open items, ICICI download plan). `docs/SN_TESTING_PROCEDURE.md` section 11 lists the tools.
- **Next downloads** (owner's login, skill only): `nifty-2022-q1-fno`, then `sensex-2024-jan-sep-fno`.
- **Next build:** a SENSEX lab for one sealed test on SENSEX Oct 2024 – Apr 2026.
- **Configuration / migration / runtime:** none. Production stays `826f0727`.

## SN201–SN210 weekly option-selling research and the resume point (Nov 14, 2026; Dev only, research only)

- **Folder:** `docs/research/fno/2026-11-14-sn201`.
  - Plan `00564b6b`; results `6847a924`, `7bdc7e73`, `4852fc05`, `8192ccf5`.
  - Engine `wk.py` (one weekly short-premium position per expiry, held to settlement); `feat.py` (HAR, ML features).
- **Result:** no weekly seller qualifies.
  - Protected (winged) sellers: 0 of 78 positive.
  - The unprotected seller WK-S made +₹3.14 lakh per lot in development (NIFTY 2022–26, every year positive), but lost on TEST (−₹23,348) and on both unseen exams:
    - NIFTY Dec 2021 – Mar 2022: −₹56,743;
    - SENSEX Oct 2024 – Apr 2026: −₹42,022.
  - HAR, LightGBM and LSTM filters fail (AUC 0.49–0.56).
  - Real quotes match the cost model.
- **Data:**
  - NIFTY Sep 2021 – Mar 2022 and SENSEX May 2024 – Apr 2026 were sealed read-only (lean mirrors: the index at every minute, options at 14:55–15:29) and are now seen.
  - ICICI downloads Nov 14: `nifty-2022-q1-fno` done; `nifty-2021-q4-fno` options 410 of 957; the `sensex-2024-jan-sep-fno` probe failed.
- **Resume point:**
  - `docs/SN_STRATEGY_HISTORY.md` section 1 and its last section ("Open items, Nov 14, 2026, after SN210");
  - `docs/SN_TESTING_PROCEDURE.md` section 12.
- **Configuration / migration / runtime:** none. Production stays `826f0727`.

## SN211–SN220 smart-exit research for the weekly seller (Nov 14, 2026; Dev only, research only)

- **Folder:** `docs/research/fno/2026-11-14-sn211`.
  - Plan `2c2d1b66`; results `2693893f`, `f8a5b533`, `436295ca`.
  - Engine `wk2.py`: a minute-level replay with exact parity to SN204's WK-S.
- **Result:**
  - The expiry-day gate keeps 97% of the development profit and cuts the worst month by 37%.
  - No exit makes the weekly seller profitable on TEST, NIFTY Dec 2021 – Mar 2022 or SENSEX Oct 2024 – Apr 2026 (−₹71k to −₹1.57 lakh over 96 weeks).
  - **No Gold v6;** Gold v5 is unchanged.
- **Data:** full-minute read-only mirrors of the exam expiries (in `_local`, not committed).
- **Resume point:**
  - `docs/SN_STRATEGY_HISTORY.md` section 1 and "Open items, Nov 14, 2026, after SN220";
  - `docs/SN_TESTING_PROCEDURE.md` section 13.
- **Configuration / migration / runtime:** none. Production stays `826f0727`.

## Gold v6 starting point: the weekly-seller dossier (Nov 14, 2026; docs only)

- `docs/SN_WEEKLY_SELLER_AND_GOLD_V6.md` records SN201–SN220 in full:
  - every recipe, development and unseen-sample number, data path and rerun command;
  - the untested ideas for the next Gold v6 attempt.
- Its pointer is in `docs/SN_STRATEGY_HISTORY.md` section 1.
- No runtime change; Production stays `826f0727`.

## Gold v6 candidate: WK-H, the hedged weekly straddle, passes an unseen exam (SN221–SN230, Nov 15, 2026; research only)

- Folder `docs/research/fno/2026-11-15-sn221`; full record in `docs/SN_WEEKLY_SELLER_AND_GOLD_V6.md` section 0.
- **WK-H:** the ATM NIFTY straddle (2 lots), sold at the first 15:15 after the last weekend before expiry, delta-hedged with NIFTY futures in half-lot steps every 15 minutes, held to settlement.
- **Unseen NIFTY Oct 2020 – Nov 2021 (once):** +₹61,511 per lot, worst month −₹6,251; unhedged sellers lost on the same weeks.
- Gold + WK-H per lot (2023 – Aug 2026): +₹8.17 lakh vs +₹6.42 lakh, worst month −₹28k vs −₹38.5k.
- Forward-paper candidate only: about ₹5 lakh margin (unverified), about 4.7 futures orders a week. A Dev paper shadow and a deploy need the owner's word.
- No runtime change; Production stays `826f0727`.
