# Independent review of round 10: sound reconciliation, important research defects

November18,2026. Dev HEAD at review start: af4513f355f67150d6dbd045711d094589a9449d.
Freeze b9aff5efffeabe0d1bffaf3d12d9ad84b4e9a77d precedes the results commit.
Local origin tracking ref also points to af4513f3; no new fetch/push was needed.
Production checkout read-only:55b5e9422d0262091719042daf4a72dbe9c94d6c.
Containers/live release were not inspected. This review did not edit Production.

## Verdict

The principal unstressed financial claims reconcile. No reason was found to
reverse the decision not to promote. The research is reproducible and its
phase-zero labels are useful. However, a PASS verifier does not establish full
simulator validity. Two execution/controller contract defects and a nomination
design defect need versioned corrections before further reliance on those parts.
The first is a future-price-at-earlier-time defect, not just a cautious caveat.

The statement "no strategy qualifies" is consistent with no production
qualification. The registered screen did nominate two configurations. They
represent one duplicate policy against a weaker primary comparator; the model
did not discover two independent strategies. Developer disclosed this honestly.

## Independently rerun

Runtime: C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe, -B, imported offline
guard. Commands from Dev:

```
python -B docs/research/simulation/2026-11-18-expiry-en126/audit11.py
python -B docs/research/simulation/2026-11-18-expiry-en126/claims11.py
python -B docs/research/simulation/2026-11-18-expiry-en126/defects11.py
```

Use the actual runtime path above if invoking them on this host. Receipts:

- `fresh-integrity11.json`:79 frozen files,2 sealed data files and tape arrays
  match. Books contain197 NIFTY and63 SENSEX expiry sessions.
- `fresh-mechanics11.json`:26 tests pass, no failures/errors.
- `fresh-verification10.json`:525 ledger identities,69 sampled reruns,
  14 selection views,8 reference wallets and66 duplicate groups pass.
  Fresh verification section took196 seconds, in addition to manifest loading.
- `claims11.json`: references, sixteen calls-only pairs, nine nearer/equal-lot
  pairs, nomination hashes and matched exit/hold factorials re-derived from
  archived daily ledgers. No new policy search.
- `defects11.json`: two synthetic contract reproductions, plus verifier gap.

The fresh verifier is a separate process using the same frozen engine, not a
second independent economic/fill model. It samples69 configurations, not all525
reruns. We did not rerun the full525 score, all768 original causal checks, or
the runtime test suite. No new strategy scoring, optimization or downloads.
All writes were redirected to this folder; archived evidence stayed untouched.

## Findings, ordered by practical importance

### R11-1 — P1: delayed-sale stress reads the future and settles early

`en71/en_lab7.py:_exe7` advances its local index before looking up the sale's
price/capacity. `en111/lab10.py:_run_day10` still passes the caller's earlier i
to `_sell`, clears pending state, updates cash, appends the closed position and
sets cooldown at that earlier i. No real pending delay is applied to the book.

Synthetic reproduction: an exit decision at228 is recorded filled at229.
Its price comes from230. Changing ONLY bar230 doubles the price recorded at229
(₹14.95 → ₹29.95), with identical input prefixes through229. This violates the
execution clock. A future bar may influence a future fill, but not an earlier
book state. Reading ahead can also free capacity early and permit reused
future-bar volume. Separate direct evidence is needed to quantify that impact.

Affected: EN124 SELL_PLUS1/ALL, their compounded stresses and any earlier
research using this helper. The ordinary/adverse fixed-policy totals without
sell-delay do not invoke it. Entry+1 uses a real pending-entry due clock and is
not the same bug. Its result remains a modelled minute-level stress.

Required successor: scheduled exit due times and actual execution timestamps,
inventory/reserve/cash retained until fill, depth/capacity consumed once per
actual bar, no admissions while the exit is pending, correct cooldown and
restart behaviour. Add a price-prefix test under sell stress. Preserve round10;
publish corrected stress results as a new version. The claim "late selling
proves exits are early" is not established by this flawed stress. The separate
fixed12-vs-fixed8 contrast remains valid under its disclosed bar model.

### R11-2 — P2: EN120 controller memory does not follow the actual book

`learn10.policy120` visits every potential event and updates `state['current']`.
The day engine later ignores many signals while open/pending, rejects others or
cannot fund them. These events have already changed the controller memory.
There is no actual flat/open/admission feedback to the array-building function.

A synthetic model picks EN111 at230 and EN87 at231; memory switches at231 even
if the230 trade remains open. This is a mismatch with the proposed flat-only
controller contract, not evidence of future-label leakage. Margin-zero cells
may be unaffected by this memory; magnitude of historical impact is unmeasured.
The existing restart test serializes the same precomputed-event policy and does
not test pending orders or actual accepted transitions. Selected stitched
policies also need their own persistent controller state, not the hypothetical
state of a component policy that was not actually selected.

Required successor: book-integrated action selection, lifecycle-frozen profiles,
accepted/rejected transition receipts, combined pending-order/wallet/controller
restart tests, and consistency through walk-forward boundaries. Re-score only
the affected procedure in a labelled corrected research run. EN120 already
failed nomination, so no deployed promotion is being withdrawn.

### R11-3 — P2: duplicate mechanism nominations consume both slots

EN115:0001 and0002 have the same ordinary/adverse ledger hash as EN111:0010.
Phase zero had already warned that response selection duplicated nearest.
`candidate_checks` uses the first comparator, REF:EN87_ONE_LOT, for EN115. This
can demonstrate a contract difference, but does not demonstrate incremental
model value or improvement over the original multi-lot EN87 policy. The same
policy fails the EN87 three-positive-years check (2023≈−₹6,2024≈−₹183).

The frozen ranking legally emitted the two IDs, but the design wasted both
nomination slots on one policy. `verify10.main` prints nomination lists without
asserting their consistency in its final PASS condition. Its PASS therefore
does not independently validate nomination correctness. No arithmetic result
is changed by this observation.

Required successor: separate deployable/mechanism comparator fields; typed
phase-zero eligibility; ledger deduplication and one canonical nomination per
policy; compare a new selector with its nearest/fallback policy too. Assert
ranking, comparator, support and uniqueness in the verifier. Keep old
registration files as historical outputs, with this addendum; do not replace
them with post-score favourites and call those pre-registered nominations.

### R11-4 — P3: exit/hold attribution is partly conflated

NIFTY adverse independent-session totals:

| Policy | Net | Continuous wallet P | Liquidation drawdown |
|---|---:|---:|---:|
| Original EN87,hold8,native runner |5,840.68|4,948.38|2,057.55|
| EN87,hold12,native runner |7,765.68|7,356.89|2,612.96|
| EN87,hold8,bank-all100 |10,250.17|8,896.37|2,057.55|
| EN87,hold12,bank-all100 |13,179.28|12,308.99|2,612.96|

Matched effects:

- bank-all at hold8:+₹4,409.49;5 changed dates;
- hold12 with native runner:+₹1,925.00;
- bank-all at hold12 against the SAME hold12 runner:+₹5,413.60;7 changed dates;
- bank-all/12 against original EN87:+₹7,338.60;17 changed dates;
- hold12 under bank-all:+₹2,929.11. Exit×hold interaction:+₹1,004.11.

The developer's totals are correct. But the entire₹7,339 cannot be called the
runner's cost, and that combined contrast does not change only five dates.
The twelve-minute wallet also has greater measured drawdown. It earns more in
this sample, not better in every risk dimension. Four families touching related
parents are not four independent confirmations. Save matched factorial tables
in COMPONENTS10 or an addendum before making a forward-policy decision.

## Claims that held up, with their limits

1. **Nearer contract:**9/9 NIFTY equal-one-lot comparisons improve. The wallet
   effects in the stored EN121 rows reconcile. SENSEX direction differs. This
   supports testing instrument/exposure choices separately; it does not prove
   that one universal nearest strike is best, or that the model forecasts moves.
2. **Calls-only OI:**all16 matched structural pairs improve. The test is better
   targeted than demanding OI for every put. Common removed opportunities mean
   there are sixteen variations of one conditional finding, not sixteen trials
   on fresh populations. Check recent periods and live source cadence.
3. **Entry delay:**E03.2 adverse₹11,586.18→₹3,642.20;EN55₹11,056.47→−₹2,480.36;
   EN87₹5,840.68→₹5,590.32. These are independent-day scenarios, not measured
   live losses or a promise that shaving60 seconds earns the difference.
   Decision-bar/quote/order chronology, missed fills and changed downstream
   admissions all contribute. Audit actual timing before changing runtime.
4. **Inert fast OI/HMM choices:**phase zero usefully diagnosed source cadence
   and admission-state saturation. They fail to identify the intended mechanism;
   they do not prove every fast information exit or market-state method fails.
5. **Cash choices by learners:**when estimated net values are negative or
   uncertain, cash can be the correct action. It is not automatically a broken
   learner. EN117's larger event set is still not a profitable training target.
6. **Unfinished write-up:**COMPONENTS10.md and a round-folder README are absent
   at review time. Shared guide/plan/handover still lead with the earlier proposal
   section. The developer disclosed this debt; it is not secretly completed.
   This new review adds pointers without rewriting their historical report.

## Why success has remained elusive

The system has found some profitable historical policies. What it has not
found is reliable evidence that one will remain profitable, retain its capital
and improve on a demanding comparator outside the searched sample.

Price moves have causes. Observable evidence of a move can arrive after the
option market has repriced. Predicting the next direction, its magnitude and
speed at an executable price after charges is a harder and different problem.
Expiry convexity enables large gains AND sharp reversals/decay; it is not an
unclaimed profit pool. Cont et al.'s contemporaneous impact evidence should
not be presented as a profitable next-return forecast. See SOURCES11.md.

The archive now has far more researched policy variations than distinct funded
decisions in EN87. Freezing each successive round is good practice, but cannot
make familiar days unseen again. Strong looking changes can come from a few
paths, lot rounding, different reserves, an easier comparator or a wallet that
would have halted before the attractive independent-session total. Complexity
does not solve a shortage of identifiable, tradeable information.

Useful inheritance is therefore specific: bank-all versus runner, controlled
contract choice, direction-specific OI, longer holding where progress pays,
and correct fast execution. Avoid another broad unmeasured HMM/filter search.
The next proposal spends most cells on these economic actions and only a small
part on new opportunities or learning. It does not promise loss-free trading.

## Recommendation and state

First fix research contracts R11-1–3 in a versioned successor. Prioritise
EN126,EN129 andEN130; then EN127/128. EN131 needs packet coverage and a read-only
live timing audit. EN132–134 test broader opportunities/capital contention.
EN135 is last and must beat its fixed components with real book feedback.

Developer specification: `docs/EXPIRY_RESEARCH_EN126_EN135.md` (10 families,
140 cells before controls/dedup:128 bar,12 packet-gated). A cell may establish
infeasibility or duplication; do not force a score or replace it after losses.

Existing E03.2/EN55, their forward registrations, normal F&O, runtime/source,
capital/configuration and Production are unchanged by this work. New family
implementations/scores are not done. Atlas unchanged: documentation research
helpers are outside its runtime-source scope. Commit/status in STATUS11.md.
