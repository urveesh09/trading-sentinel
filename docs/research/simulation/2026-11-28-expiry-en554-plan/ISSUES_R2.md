# Claude R1 issues and planner disposition

Original proposal and Claude review R1 are immutable. PROPOSAL-R2.md is the
replacement submitted to the same reviewer session. All market results remain
unchanged; no new price score or count sweep has been run. Ordinary design
repairs were resolved within the owner's planning scope.

| R1 issue | Planner disposition and exact change |
|---|---|
|1: hard-coded date/lot/tick/menu/evidence paths|Accept. Require a new dated adapter, preserving frozen sources; byte-identical Nov17 ledgers and original financial audit before another date. EN554 now NIFTY-only.|
|2: reserved Nov23|Accept. If chronological eligible Q falls on a reserved date, record RESERVED_AWAIT_OWNER and suspend the batch there. Do not open or silently skip it. No new approval requested in this planning turn.|
|3: estimand|Accept. Per-date retest−first-break net at one lot, each arrival separately; nonpositive mean in either is no paired improvement. No qualification claim; unresolved arms invalidate complete-batch improvement, with bounds shown.|
|4: missing original range fields|Accept. Serialize original edge/high/low/ATR/K, actual break displacement and clocks separately from the existing return-price boundary. Assert from witness49.prefix.|
|5: reclaim/band ambiguity|Accept design refinement. Reclaim>K after the return, K=max(.05,.25ATR) fixed before outcomes; band[0,K] needs a strictly post-break above-K observation before touch. Same original120s window.|
|6: likely dedup aliases|Accept and replace the weak B/C rules. One causal per-side midpoint-reset excursion ID, count-only before money. One dedup contrast only if funded campaigns merge in both arrivals. This is dependence/exposure diagnosis, not an asserted alpha gain.|
|7: limit test cannot prove prediction|Accept. Restate as price-protection/retry selection. One-lot primary, size changes separate; first-quote C alias check.|
|8: route selection/headroom|Accept. Exact original pre-setup selection clock with strict reads for all routes; dated ATM/one-step ITM; report each route's ceiling headroom and one/full aliases.|
|9: undefined boundary D|Accept. Use K consistently. New call level=min(edge−K,return); put level=max(edge+K,return), never tighter than return. Explicit post-hoc one-level diagnostic.|
|10: exit family cancels buys|Accept. Preserve buys. Checkpoint at/before fill gives DEADLINE_NOT_APPLICABLE and retains C0. Reclaim semantics share EN555-B; no independent-confirmation claim.|
|11: latch semantics|Accept. Earliest otherwise-admissible cue while flat/ready latches; fires at next check despite later outside index, subject to fresh quote, original ceiling, cash and episode/session expiry. Never save occupied-state cues.|
|12: policy/ledger cap|Accept arithmetic clarification.24 new policies includes12 clock phases; plus1 shared reference=25 policy records, at most300 whole-book scenario records. Allocation table included. Registration/integration future stages excluded until separate freeze/budget.|
|13: exposed sign selection|Accept. No best-on-Nov17 nomination. Activated entry alternatives remain declared secondaries if later observed; target exits are predeclared paired secondaries. Unchanged EN527+C0 remains primary.|
|14: six-attempt cap displacement|Accept. One shared limit across sources, counting admitted intents including non-fills. Nov17 retest's early six attempts displace the later P21 cue; no source-specific quota rescue.|
|15: reviewer cannot hash/run tests|Planner independently validates actual SHA/packets and re-ran all101 mechanics tests,5,664 financial rows and144 retest prefix witnesses. This is not a claim Claude independently executed them.|

## Additional checks after the initial EVIDENCE snapshot

The EVIDENCE.md statement that the prior95 tests had not yet been re-run
describes the initial draft. During R1, without editing tracked files:

- EN516 `tests46.py`:95 tests pass;19,515 ledger transitions /1,200 seeded paths.
- EN553 `witness49.py` without --save:144 entry witnesses (48 each break,
  retest and bid-retest), native one-lot P21 buy joins reproduced; aliases
  confirmed84 bid/spread,76 friction/noise,42 each liquidation comparison.
- Together with six test49 checks,101 mechanics tests pass this turn.

Root/code atlas navigation was read by the planner. R1 transparently did not
read all required root guides or the original nearest-old reports. Ask the
resumed reviewer to read bounded root prefixes/WORKFLOW and the EN14/30 source
reports before final judgment, and retain its independent scope limitations.

No remaining risk authorization change is proposed. Reserved-data usage and
new acquisitions remain outside this plan. Claude may retain DATA_BLOCKED or
SUPPORT_BLOCKED for those monetary stages while approving their registration
or count-only work.
