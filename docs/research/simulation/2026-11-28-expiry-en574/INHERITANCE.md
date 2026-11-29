# Inheritance: how to continue EN574-EN575 development and testing

Read this, then [CHECKPOINT.md](CHECKPOINT.md). It is written so a compacted or
fresh session can continue without rereading the whole proposal. Where it and
the proposal disagree, the proposal and its resolution win.

## 1. Owner instructions for this round (2026-11-28, updated 2026-11-29)

* Do the family-tester work **yourself** ("embody that agent"). Do not launch a
  tester subagent.
* 2026-11-28 said not to run family-validator. **2026-11-29 allows it:** run it
  in a separate claude2 session through the claude-delegate relay and tell the
  owner its model (claude-opus-5-5, medium), so this session's context is not
  spent on validation. Run it once, after both families are committed. This
  session itself uses the claude2 account (Pro), so the usage limit is shared.
* "Make it count, ensure correctness." Leave a checkpoint with results and
  blockers. The owner is sensitive to usage: no repeated runs, short output,
  show real results.
* On 2026-11-29 the owner asked to continue and get it done.
* **Sections 6A and 6B below are done** (kept as the record of what was planned).
  EN575 is SIGN_ONLY. family-validator returned PASS on 2026-11-29 and nothing
  remains in this batch. CHECKPOINT.md is the current state. Do not re-run the
  T1 score.

## 2. Governing documents and identities

Folder `../2026-11-28-expiry-en574-plan/`:

| File | SHA256 |
|---|---|
| PROPOSAL-R2.md | dc49caa4695d4409bdbac82a5efd6af23e07bc8d9158712c1ba57fc2f15a5fd9 |
| REVIEW_RESOLUTION.md (conditions C1-C5) | ff3cec248edb9b4f502bc4091c2fdb93d69fadd7696ad0d34b87c046788b8ef5 |
| derivation-episodes.json (witness) | 079d5c3fd580e8d4576f225f0eeea45fc5cbb99db5473f873f91bdc8582b2215 |
| derivation-results.json | a806dbd34e4dd5f93b14781f212a6b6f3436731c2866f28cc44ba4c542ff3ce3 |
| cohort-register.json | 788eb8d9a3e8c93b2561dd7ccd4585b6cbdfb84984b7945118d24b5347a1bfc2 |
| boundary-check.json | e6555764a4c8249d4a25dc7fcadbf01a1f12df35df17fa494d5cd7a4328de5ab |

Rules: `.claude/agents/family-tester.md` and
`docs/agents/family-research/TESTING_PLAYBOOK.md`. At most three families per
run. Batch I is EN574 then EN575; do not start Batch J in the same run. Use the
shared engine; no per-family adapter, book, fill, fee, cash or audit code.

Binding conditions: **C1** SX stamp tests before EN582 scoring. **C2** index
stamp test on T1 after the EN575 freeze, before scoring. **C3** reproduce
boundary-check.json on D0 and report the seconds 0-5 exclusion on T1 as a
secondary, never adopted. **C4** C1 is opened at most once in total. **C5**
packet wording only: EN577 null (A) priced .25s base, 3s base, .25s NBLP; null
(B) .25s base and NBLP.

## 3. Data rules

* D0 (42 NIFTY 2026): may be read in full. Never evidence for S1.
* T1 (52 NIFTY 2024-25): outcomes only after the committed EN575 freeze.
* C1 (52, sealed): copy and counts only. Never build its tape, U or probes.
* SX (63): availability only in this batch.
* Never open reserved NIFTY 2026-11-23 or SENSEX 2026-11-19, or unknown dates.
* Archive (read-only, `mode=ro`): the `source` path in
  `../2026-11-28-expiry-en564/roster.json`.
* No download, broker call, runtime or setting change, push or deployment.
  Never touch Production.
* Known slip: NIFTY-2024-01-11 is C1 and `sessions574.py` names it in its
  repeat-copy check. See the checkpoint; change that key to a T1 date before
  any rebuild.

## 4. Environment and commands

Run from `C:/Users/Urveesh/Desktop/trading-sentinel`, branch
`codex/production-correction-hedge-p0`.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
PY=C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe   # 3.11.9, NumPy 1.26.4
m=docs.research.simulation.expiry_replay
D=docs/research/simulation/2026-11-28-expiry-en574
$PY -B -W error::RuntimeWarning -m unittest $m.test_engine $m.test_bars $m.test_cp_underlying   # 42 OK
$PY -B -W error::RuntimeWarning -m $m.parity
$PY -B -W error::RuntimeWarning -m $m.raw_parity
$PY -B -W error::RuntimeWarning $D/barlane_identity574.py   # digest 0560cd26..., about 1-2 min
$PY -B $D/sessions574.py verify                             # 209 hashes
$PY -B -W error::RuntimeWarning $D/witness574.py <new file under $D/_local>   # about 1-2 min
```

Rerun the engine gates only if an engine file changes.

## 5. What exists

| File | Role |
|---|---|
| ../expiry_replay/cp_underlying.py | `ParitySession`, `ParityBarTape`. U token 1 (close-only), minute index token 2 (ask at width 60), options from token 3. `view.parity` = strike, open, open_paise, ce, pe from 09:16. `tape.coverage()["parity"]`. |
| ../expiry_replay/bar_snapshot.py `mixed_snapshot` | Copy-only snapshot. Returns (sha, row counts). |
| ../expiry_replay/bar_replay.py, audit.py | `BarRules(..., no_better_than_last=True)`; attempts keep `decision_close`; both need native-width bars. |
| cpf.py | `ProbeSource(opening, arithmetic)`, `setup_at`, `run_series(series, opening, arithmetic)`. IEEE: rupee doubles. EXACT: integer paise. Probe keys: break, side, edge, setup, atr (rupees), returned, day_direction, counter_day, end. |
| s1_policy.py | Engine policy `make_bar_entry({"rule":"S1","arithmetic":...})`; needs every second from 13:00:01; `policy.source.probes`, `policy.counts`. Helpers `fresh_leg`, `ceiling`, `day_leg`. A study.json using it must list cpf.py in `dependencies`. |
| sessions574.py | `manifests("D0"/"T1"/"C1"/"SX")` yields (date, manifest path) after a hash check. Calendar 13:00, 15:00, flat 15:13, last sale 15:14. Tariff and lot come from the EN564 manifests. |
| witness574.py | `engine_run(tape, last_clock, arithmetic)`, `u_map(tape, arithmetic)`, `with_future`. |
| stage_docs574.py | `stage <MARKER> <section.md>` before a commit, `verify <MARKER>` right after. |

## 6. Next steps, in order

### A. Finish EN574

1. **`test_cpf.py`**: synthetic source cases (segment minimum of 48, H > L,
   buffer boundary, up checked before down, 120 s life and lock, gap over 5 s,
   return needs a changed U, probe active through selection, ties in both
   arithmetics) and policy cases (stale or zero-volume leg gives
   NO_FRESH_LEG, ceiling rounds down, deadline min(break+120, 15:00)).
2. **Stamp gate 1 (D0 index, blocking):** 1 s index OHLC over [s, s+60) equals
   the minute bar stamped s in at least 99.9% of minutes. The 1 s index is in
   the EN564 sealed D0 sqlite (`../2026-11-28-expiry-en564/_local/sessions/`),
   minute bars are in the mixed snapshot. Planning: 15,720 of 15,720; the
   end-stamp reading matched 0.31%. It is a check only, never an S1 input.
3. **Stamp gate 2 (T1 options, per calendar year, blocking):** last
   positive-volume 1 s close of the strike-K CE and PE over [s, s+60), against
   the archive 1-minute option bar close stamped s with volume, s from 13:00
   to 15:07. Within one tick (0.05) at least 60% **and** at least three times
   the [s-60, s) share. Never C1. No returns. D0 calibration: 77.1% against
   12.0%; reproduce it first.
4. **Census:** per-date U coverage for T1 and SX through the tape. C1 uses only
   the counts already in session-register.json.
5. **C3** on D0. Write it before opening `boundary_check.py`. Targets:
   * counter-day cues at seconds 0-5 of the minute: 30/213 (14.1%); all
     returns 66/490 (13.5%). Ten-second bins, counter-day 42,36,31,33,32,39;
     all 102,88,80,72,67,81;
   * all counter-day: ATR T .453 (median .562, positive 29 of 41, sd .906,
     t 3.2, without top two .346); points 4.964 (t 3.75, without top two 3.966);
   * excluding seconds 0-5 (183 cues): T .622 (t 3.87, without top two .488);
     points 6.004 (t 4.33);
   * S1 entry gap (next eligible print minus decision close, rupees a unit):
     .25s -0.1261 on 211 entries, excluded -0.0732 on 181; 3s -0.2467 on 212,
     excluded -0.1821 on 182. The exact eligibility rule is not in this note;
     derive it, and if counts differ read the planner script and say so;
   * stamp lag correlation (the C2 statistic): start .908 on 4,805 minutes,
     end .048 on 4,807.
6. **Probe origin (D0 only, no orders):** run CPF on native 1 s index closes.
   Split parity counter-day probes into those with a same-side native break
   within 15 s (one to one, nearest first) and parity-only; native-only is a
   third class. Same 480 s outcome and null. Report lead-lag of matched
   breaks. Under 3 dates or 10 cues in a class is UNDERPOWERED. It can never
   filter S1. Planning reference: 692 parity and 927 native breaks; recall
   40.8%, precision 54.6%.
7. BRIDGE.md, PROBE_ORIGIN.md, census receipt, then one EN574 results commit.
   Any failed blocking test stops the batch.

### B. EN575 (direction only, no orders)

**Estimand (section 4.5).** For each counter-day return at clock t:
`y = D * (c_end - c_ref)`. c_ref is the close of the first one-minute index bar
ending at or after t (its start is `ceil(t/60)*60 - 60`). c_end is the close of
the bar starting 480 s after that start. Null: every clock 13:00:01+60k with
U(t-1) present, same y with D at that clock. Per date
`x = (mean cue y - mean null y) / a`; a is the **upper median** (sorted[n//2])
of setup ATR over all return probes of the date, both classes. **T** is the mean
x over dates with a counter-day cue.

**Placebo.** Per draw, dates ascending, one `randrange(7199)` per date added to
all that date's cue clocks, wrapped inside [13:00:01, 14:59:59]; recompute D at
the shifted clock; drop missing values. `random.Random(20261128)`, 10,000
draws, `p = (1 + #{T* >= T}) / (N + 1)`. The D0 witness uses 5,000 draws and
must give p = 0.0068; use that to settle which dates consume random numbers.

**Pullback control T_pb.** `r(t) = D(t) * (U(t-1) - U(t-121))`. Pool: every
clock 13:00:01-14:59:59 with both U values and an outcome. Cuts at sorted
positions n*q//5 for q = 1..4, bins by `bisect_right`. A cue's matched value is
the mean y of pool clocks in its bin more than 60 s away. Per date, mean of
(cue y - matched) divided by a; T_pb is the mean over dates. Report the
distribution of cue r minus the matched-bin mean r.

**Contrasts.** (A) T with p. (B) all returns: share continuing the break
direction and mean. (C) with-day excess, predicted at or below zero. (D) T_pb.

**Secondaries, never a replacement:** decile T_pb, 300 s window, points, 180 s
and 900 s, periods (before 2024-11-20; to 2025-08-31; from 2025-09-01), probe
side, paid population (fresh day leg at the cue and one lot affordable with a
fresh book at the ceiling), dates with at least 80% coverage, the C3 exclusion,
and **exact-paise arithmetic**. Parity-versus-cash check after the freeze: U
minus the index minute close at each minute end; share of cues where D from U
equals D from the last completed minute close; T recomputed with that D.

**D0 targets to reproduce before touching T1** (also in
derivation-results.json): points excess +4.96 (t 3.75, 29 of 41, +3.97 without
the two largest); T +.453 (t 3.20), p .0068; T_pb points +4.05 (t 3.19, 27 of
41), ATR +.364 (t 2.57); deciles +3.95, ATR +.353 (t 2.45), with the median
cue-minus-bin recent move going from +.33 to -.05 points; 300 s +3.51 (t 2.97);
180 s +2.00; 900 s +3.99; with-day -0.34 (t -0.29); all returns continue 44.9%
of 490; counter-day day-direction share 60.6%; paid 172 cues on 32 dates,
+7.23 (t 4.11); refused 41 cues +0.27 (sd 13.4, t 0.08).

**Order:** write the scorer and a **separately written** recomputation (do not
import the scorer or cpf there) -> reproduce D0 -> freeze (rules, both scripts,
session register, engine files, runtime; arithmetic choice above stated) ->
commit the freeze -> count gate: at least 30 T1 dates with a counter-day cue,
else UNDERPOWERED -> **C2**: per calendar year over T1,
`close(s) - close(s-60)` of stored minute closes must correlate more with
`U(s+60) - U(s)` than with `U(s) - U(s-60)`, in both years -> score once ->
independent recomputation -> TRANSFER.md (per-date table, placebo
distribution, secondaries) -> results commit -> checkpoint and stop.

**Decision labels.** FALSIFIED if T <= 0: retire the premise, no EN576-583, C1
stays sealed. TRANSFERRED if T > 0, p <= .05, T without its two largest dates
> 0 and T_pb > 0. PULLBACK_ONLY if T > 0 and T_pb <= 0: money stages may run,
no probe-specific claim, C1 stays sealed. SIGN_ONLY for any other T > 0 with
T_pb > 0: money stages open. Power at n=48: 97% / 53% / 30% at full, half and
one third of the D0 effect.

### C. Later batches (not this run)

J: EN576, EN577, EN581 (needs EN575 T > 0). K: EN578-580 (needs S1 .25s gross
> 0). L: EN582 (C1 SX stamp tests first). M: EN583 alone, only through its
triggers. Read the proposal sections 4-8 before starting any of them.

## 7. Delivery habits

* One results commit per tested family; engine changes in separate `engine:`
  commits with all gates rerun.
* Each commit: add one short guide section with `stage_docs574.py`, then
  verify. It prefixes SYSTEM_GUIDE, NEXT_AGENT_PLAN and HANDOVER_CHECKLIST and
  keeps other people's unstaged tails. The atlas covers only python-engine,
  agent and node-gateway.
* Unrelated work is dirty in this tree (1,197 unstaged +/- lines in tracked
  files, plus untracked files). Never `git add -A`, revert or stash it. Other
  sessions may commit here; check HEAD first.
* End commit messages with the attribution lines the session provides.

## 8. Practical traps

* A long inline bash heredoc with mixed quotes failed to parse; save scripts to
  a file and run them.
* `cd` in the Bash tool moves the session directory. Use absolute paths.
* The workflow freeze binding skips engine files whose names start with
  `test_` or `parity`; keep new engine modules out of those prefixes.
* Engine extension changed engine file hashes: older study freezes must be
  verified from their own commits.
* Under the 1 s lag, a bar starting at t-1 is not visible at t. Test fixtures
  must end the decision bar at t-1.
