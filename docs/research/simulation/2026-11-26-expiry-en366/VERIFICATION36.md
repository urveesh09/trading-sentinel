# Verification and reproduction: EN366–EN380 (round 36)

Dev only, on branch `codex/production-correction-hedge-p0`. There was no change to Production, runtime, normal F&O, configuration, broker, provider or recorder. Nothing was pushed or deployed. Other agents' unstaged edits are preserved (shared-guide diff counts 72 / 81 / 64 unchanged).

## Commits

| Commit | Role |
|---|---|
| `a1175116` | Proposal (audit agent) |
| `51bf128b` | Freeze 1. Its score aborted on a worker bug before any ledger was read (IMPL36 Amendment 36b) |
| `132cb9df` | Freeze 36b: the fix, a worker regression test and all receipts rerun. The score ran once from here |
| results commit | Ledger index, verification, stress, archive, evaluation, reports, lessons |

## Checks

**Reference parity (`parity36.json`): PASS.** 65 archived reference books reproduce by full-record dict equality with hooks36 installed: B, MG, S15, L, EC2, EN352~B/MG, EN360:0003, EN361:0001/0005 and EN364:0003, on every archived lane, index and controller.

**Mechanics (`test36.json`): 18 PASS.** The tests cover:
- hooks inert without `r36`, and restored after an exception;
- features ignore future bars;
- future labels cannot change any forecast, cushion or prediction;
- strictly prior windows, and an unready model admits nothing;
- each label equals the engine outcome;
- a stop wins a target tie, and safety outranks the policy exits;
- put/call signs;
- the held-state dataset;
- the runner integer rule;
- every CELL/CONTROL runs every scoring arm and controller;
- worker round trip, and **the actual worker for every case kind** (added after attempt 1);
- funded restart equality;
- controllers including AUTHORIZED10;
- Kelly is zero without an edge;
- bundle quotas never create cash.

**Activity counts (`phase0-36.json`).** Activity only, with no money: plans, campaigns, orders and exit reasons for 237 cases.

**Independent pre-verification (`verify36-pre.json`): PASS.** It was written by a separate agent from IMPL36 only, without reading the implementation. It checks:
- 34,423 feature rows and 172,115 index labels;
- pool tags on 11,007 keys;
- 351,780 of 351,780 label cells (class, net, fills, fees) from its own bar-by-bar simulator;
- 16 V0 refits (status, cushion, 889 predictions);
- chronology on 12,576 spec days.

It also found the label-cap bug, which was fixed before money (Amendment A item 7).

**Score: 1,221 ledgers, one run from freeze 36b.** The 65 reference ledgers are byte copies of the archive.

**Independent post-verification.**
- `verification36.json` (the original) is preserved with status **FAIL**. Its money checks all passed:
  - 730,850 fee and cash events, lots, unresolved positions and capacity;
  - 218,715 wallet days on 3,657 wallet paths;
  - group reserves and entry minutes on 66,925 groups;
  - native abstentions.

  The failures were rule-check coverage gaps: four exit reasons not yet described to the checker, the CAL36 controller read from the key suffix, double-counted lots, the V0 policy applied to B-stream groups, and the native review cadence.
- `verification36b.json` (versioned triage) is **PASS**. Each failure was resolved as a verifier reading gap, with examples, and **no engine defect was found**.
  - Review cadence matches the engine's trace on 3,760 of 3,760 groups.
  - Rule checks pass: STOP36 2,627, HORIZON36 2,750, TARGET36 434, TAIL36 16, INVALID36 104, ADD36 54, BANK36 326, and 6,898 no-missed-trigger checks.
  - Not checked by the verifier: BANK36's value leg (302 sells) and CHECK_SELL36's head-value leg (154 sells).

**Fresh-process reruns.**
- 29 of 29 were content-identical in the post-verification.
- 11 hit the inherited 900 MB memory guard while stress was running. They were rerun afterwards (`fresh36b.json`).

**Stress (`stress36.json`): PASS.** 192 active cases × 8 arms (SPREAD2, PART5, JOINT1, EXIT_LATE5 and four native polling phases) × controllers, giving 4,896 files.

**Archive (`archive36.json`): PASS.** 6,117 ledgers zipped and restored byte-identically.

**Diagnostics (`diagnostics36.json`).**
- `diagnostics36.py` attempt 1 failed on raw native MG plans (KeyError 'j'). Its log is kept.
- The versioned `diagnostics36b.py` resolves the contract with the engine's own native picker.

**Evaluation (`evaluation36.json`) and reports.** Every case, comparison, attribution, bootstrap interval, power figure, family-max p (calibrated, false-alarm rate 0.115 ≤ 0.15), forecast score and verdict.

## Disclosed problems

1. **Score attempt 1** aborted unread (Amendment 36b).
2. **Label-cap bug** found by the verifier before money; every artifact was rebuilt.
3. **Parity attempt 1** stopped because I edited the source while it ran. All of its books had matched.
4. **EN376 B-context cells with a 25% fraction** sell everything when the remainder is zero, before the head-support check. This contradicts Amendment A's description, which said those cells would leave the parent book unchanged.
5. **EN376–EN378 "~V0" rows** use V0's entries with the inherited LEASE exits (no `policy` in the proposal settings). The within-family contrasts are still matched.
6. **Post-score tools.** The verifier triage (`verify36b`), `diagnostics36b`, `archive36` and `fresh36b` were written after the freeze. They read and check files only; none changes a ledger.

## Reproduce

Run with `C:\Users\Urveesh\sentinel-ml-venv\Scripts\python.exe -B` in this folder:

```text
labels36.py 4
specs36.py
run36.py parity
test36.py --receipt
run36.py counts 3
run36.py prepare
run36.py score 4
verify36.py pre
verify36.py post --fresh-code "import run36 as Q; Q.rescore_to('{key}', r'{out}')"
verify36b.py
stress36.py 3
diagnostics36b.py
archive36.py
evaluate36.py --receipts test36.json verify36-pre.json
report36.py
```

`score` refuses a second run and `prepare` refuses an existing freeze.

## Caveats

- Exposed history only.
- Minute OHLC proxies for fills; no quote lifecycle or depth.
- Normalized lots 65/20 and a synthetic spread.
- Native results cover 2 dates.
