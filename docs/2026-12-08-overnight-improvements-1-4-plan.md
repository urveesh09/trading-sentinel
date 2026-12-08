# Overnight EDGE improvements 1-4 - plan slice

Owner request 2026-12-08: develop suggestions 1-4 from the overnight review, each tested on the
simulation lab (`test/`, git-ignored) by a separate tester, then stop for owner review.
Status: Dev commit `6aaee358`; deployed Dec 8 evening by PR #145 (Production `cbe1fea8`, verify_deployment exit 0).

## 1. Daily price cache for the overnight book (bug) - ON-DATA
- Problem: T22-U (3a9f674f, Oct 22) narrowed the 08:00 penny-universe refresh's history reads to the
  penny band [1, 55] EQ names. The overnight book read its universe and regime proxy (NIFTYBEES) from
  that cache as a side effect: from 2026-10-23 ~2,560 names (every -BE twin, closes 55-60, NIFTYBEES)
  froze at 2026-10-21; the book's universe fell from ~1,000 to ~630 and its regime read stale prices.
  Production evidence (read-only): ~3,000 names fetched per day until Oct 21, ~950 from Oct 23.
- Files: `penny_universe.py` (`overnight_history_symbols`, union in `refresh_from_kite`, overnight-only
  metrics dropped), `edge_overnight_paper.py` (`proxy_history_gap`, `regime_proxy_stale` in the ENTRY
  receipt and a WARNING line in the notice).
- Checks: tests/test_penny_universe_refresh.py (scope, unchanged written universe),
  tests/test_edge_overnight_paper.py (gap detection, receipt field).

## 2. ON_LIMIT shadow: buy limit at the 15:20 LTP - ON-LIMIT
- Problem: the walk above the 15:20 LTP cost Rs 3,299 over the book's first 100 trades (net -Rs 814).
- Change: new shadow; book's picks/sizes/refusals as PENDING rows in `edge_overnight_limit_orders`;
  `work_limit_orders` re-quotes every 20 s to 15:29:30 (`limit_fill`: asks at/below the limit cover the
  order, or a print below the limit after placement with >= 2x the order traded since); filled at the
  limit, else EXPIRED; LIMIT receipt + notice. Scheduler: the 15:20 job flushes the entry notice then
  works the limits; `catch_up` resumes them after a restart.
- Checks: tests/test_overnight_limit.py.

## 3. Auction-capacity exit measurement - ON-AUCTION
- Problem: exits are booked at the opening price; at the 09:17 bid the same trades lose (live: +Rs 317
  vs -Rs 4,342 on 77 trades).
- Change: 09:13 job `record_auction_evidence` (opening price + matched volume of held names, judged by
  `penny_auction_forward.quality`) into `edge_overnight_auction_evidence`; every auction exit records
  `capacity_exit_price/net` = open for up to 10% of the auction volume, rest walked down the 09:17 bids,
  plus `auction_volume`, `capacity_basis`; notice line. Booked exit unchanged (measurement only).
- Checks: tests/test_overnight_auction.py.

## 4. ON_MO_ONLY shadow - ON-MO
- Change: `OvernightShadow.kinds`; new shadow admitting only MO kinds (a skipped pick uses no slot).
- Checks: tests/test_overnight_mo_only.py; three exact-config/ count tests updated for the new field.

## Configuration / migration impact
No settings added. New store tables (`edge_overnight_limit_orders`, `edge_overnight_auction_evidence`)
and new nullable columns on the trade tables (created by `_store`). New scheduler job
`edge_overnight_auction_evidence` (09:13). The 15:20 entry job now runs until ~15:29:30.
The 08:00 universe refresh reads ~300-400 more daily histories (cache only).

## Rollout / rollback
After owner review: commit in Dev, PR, merge, deploy through GitHub. Rollback = revert the commit;
the new tables and columns are additive and ignored by older code.

## Remaining
- Tester results: test/runs/sugg-01..04/RESULT.md (lab, git-ignored).
- On commit: update docs/SYSTEM_GUIDE.md and docs/NEXT_AGENT_PLAN.md, regenerate the atlas.
- Suggestions 5-10 after review.

## Verification (2026-12-08, Dev only)
- Full engine suite: 6,555 passed, 4 skipped (before the tester-2 fixes); after them the overnight /
  scheduler / golden subset: 878 passed. Golden files regenerated for the one new job (09:13/09:14).
- Testers (lab reports, git-ignored): test/runs/sugg-0{1,2,3,4}/RESULT.md. All four: code PASS WITH NOTES.
- Fixes applied from testers: (1) stale-proxy check compares with the newest cached session (no holiday
  false alarm); (3) AUCTION_MATCH_TRADES widened to 09:07-09:12 (Production match trades are stamped
  09:08:50-09:09:50; the first version refused every real packet), refused packets not counted as
  measured, unpriceable exits named, 09:14 retry; (2) fills need a snapshot after placement, a
  traded-through fill needs two polls below the limit with 2x the order traded between them, late
  resume expires orders and records the receipt, earlier-day PENDING orders expire; (4) comment order.
- Not fixed (pre-existing, for later): `_is_non_equity_symbol` misses ~330 ETFs; the auction-forward
  store's own MATCH window has the same 09:10 start (refuses real packets).
