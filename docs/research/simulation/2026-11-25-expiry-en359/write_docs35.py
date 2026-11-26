"""Render the checked combined report and complete successor inheritance."""
from collections import Counter
import run35 as Q


def write(name,text):
    (Q.HERE/name).write_text(text.strip()+'\n',encoding='utf-8',newline='\n')


def main():
    Q.verify_freeze()
    for name in ('completed35','diagnostics35','verification35','stress35','supplement35','explanation35'):
        assert Q.R.read(Q.HERE/(name+'.json'))['status']=='PASS',name
    summary=Q.R.read(Q.HERE/'summary35.json')['rows'];lookup={'|'.join(r[k] for k in ('config','lane','index','controller')):r for r in summary}
    def row(cid,lane='SECOND',u='NIFTY',ctl='PRIMARY'):return lookup['|'.join((cid,lane,u,ctl))]
    screens=Q.R.read(Q.HERE/'screens35.json')['rows'];leads=[r for r in screens if r['development_lead']]
    assert not leads,'Review actual qualified screen before writing no-lead conclusion'
    ver=Q.R.read(Q.HERE/'verification35.json');stress=Q.R.read(Q.HERE/'stress35.json');sup=Q.R.read(Q.HERE/'supplement35.json')
    forecast=next(r for r in Q.R.read(Q.HERE/'forecast-diagnostic35.json')['rows'] if r['lane']=='MINUTE' and r['cohort']=='NIFTY' and r['W']==10 and r['decay']=='MIN_NEGATIVE' and r['H']==2)
    phase=Q.R.read(Q.HERE/'clock-phase-summary35.json')['rows']
    mgphase={r['clock']:r for r in phase if r['subject']=='MG_NET' and r['cohort']=='NIFTY' and r['controller']=='PRIMARY' and r['model']=='ordinary' and r['poll']==[15,7]}
    labels=forecast['known'];ec=row('EN344:0004','MINUTE');deadline=row('EN360:0003','MINUTE')
    table=['| Native NIFTY core, independent modeled sessions | Ordinary net | Adverse net | Ordinary marked DD | Funded dates |','|---|---:|---:|---:|---:|']
    for cid in ('REF34:B','REF34:S15','REF34:MG','EN344:0004','EN360:0003','EN360:0005','EN361:0001','EN361:0005',
                'EN352:0003~MG','EN362:0001~MG','EN362:0003~MG','EN358:0008','EN364:0003'):
        r=row(cid);o,a=r['independent']['ordinary'],r['independent']['adverse']
        table.append(f"| {cid} | {o['net']:.2f} | {a['net']:.2f} | {r['continuous']['ordinary']['dd']:.2f} | {o['funded_days']} |")
    write('LESSONS35.md',f'''
# Seven after-learning families: conclusions

No new successor qualifies. All {len(screens)} matched-control/context development screens fail or are inconclusive. No live qualification or formal significance is claimed. Cash is not an active profitable strategy.

Monetary amounts are rupees, after modeled fees unless stated. B is a research control, not the deployed E03.2 strategy.

## What failed, with a more specific diagnosis

The EC2 forecast predicts a short-horizon continuation that does not occur on average at its selected entry episodes. On {labels} old NIFTY labels, W10/MIN_NEGATIVE/H2 predicts a mean bid move of {forecast['mean_forecast']:.4f}; the realized endpoint mean is {forecast['mean_actual']:.4f}. Forecast RMSE {forecast['rmse_forecast']:.4f} exceeds the zero-move forecast {forecast['rmse_zero']:.4f}; the raw amplitude slope is {forecast['calibration_slope']:.4f}. Only {forecast['positive_cost_mark_share']:.1%} of endpoint marks cover the modeled one-lot spread and fees. These are same-contract future bid labels, not executable fills.

This distinguishes entry error from overholding. A fixed SOURCE-two-minute exit improves old NIFTY ordinary independent net {ec['independent']['ordinary']['net']:.2f} to {deadline['independent']['ordinary']['net']:.2f}, but still loses. One-,two- and four-minute horizons all remain negative. Faster exits mitigate part of this book's loss; they cannot turn an overoptimistic continuation forecast into an edge. The two-date native gain does not override the exposed historical loss.

Strictly previous-expiry calibration produces no NIFTY trades in all four variants. That is the appropriate abstention when the past forecast/realized relationship is inadequate, not a smarter source of profitable entries. Inspect CALIBRATION35 for every date, including unknown support and zero amplitudes, and the all-date independent checks in supplement35. No threshold was relaxed to force activity.

## What is worth retaining, without promotion

EN361 holds quantity at one lot. The economic ceiling keeps roughly the same two-date NIFTY profit as a static ceiling and substantially lowers marked drawdown. Thus reserve-induced size is not the entire mechanism: prices and accepted campaigns matter. It is still two exposed dates, with no depth/queue evidence; do not tune or deploy the apparent best ceiling.

EN362's giveback conditions mostly reproduce the matched early-arming controls. Arming at 0.5R still protects the previously identified MG winner; moving to 0.75R misses that benefit. The additional giveback percentages do not produce an independently supported improvement. Repeated identical outcomes are aliases on these tapes, not independent confirmations.

EN364 retains the S15 parent while managing its MG auxiliary earlier. It improves the small supplied sample, and paid additions increase the total, but it does not create a new historical entry edge. Parent and auxiliary compete for the same cash, attempts and quota. Separate controls, component attribution and both capital controllers are mandatory.

EN365 repairs an isolated replay-clock fragility: a review due between poll times is serviced on the next eligible observed poll. Exact modulo guards could otherwise skip native stops/time management, additions or fast overlays. One-second default financial parity is preserved. Off-phase full-wallet results and actual inner-review counts are in CLOCK_PHASE35. A repaired clock can reduce apparent profit by restoring a missed exit. This is not evidence of a defect in the deployed scheduler and no Production source was changed.

Concrete example: on the two core NIFTY dates, ordinary MG with period15/phase7 appears to earn {mgphase['ABSOLUTE']['continuous']['P']:.2f} under exact-clock management, but makes {mgphase['ELAPSED']['continuous']['P']:.2f} when due management is actually serviced. The coherent run records {mgphase['ELAPSED']['inner_reviews']} rather than the absolute run's {mgphase['ABSOLUTE']['inner_reviews']}. Treating the skipped-check gain as an improvement would be wrong. B and S15 admit no core trades in the shifted phase arms, so their funded management is covered by default parity and seeded restart/unit checks, not demonstrated by empty phase wallets.

## Complete family disposition

| Family | Question answered | Disposition |
|---|---|---|
| EN359 | Forecast amplitude/horizon accuracy; same-input minute/native/60-second bridge | Overprediction diagnosed; resolution/admission effects retained separately. Diagnostic only. |
| EN360 | Does matching the forecast horizon fix EC2? | Loss reduced; all old NIFTY horizon arms still negative. No successor. |
| EN361 | Is the ceiling benefit only smaller quantity? | One-lot contrast retains a price/admission effect on two dates; insufficient evidence. |
| EN362 | Does explicit giveback improve early profit arming? | Mostly aliases; higher arming loses the known benefit. |
| EN363 | Does prior-expiry calibration make the estimate usable? | No NIFTY trades; honest abstention, not profitable activity. |
| EN364 | Can S15 plus earlier auxiliary management combine the good parts? | Small native gains, shared-capital effects and very small sample; no nomination. |
| EN365 | Do offset polls actually run inner reviews? | Coherent research clock and full-wallet phase checks; mechanics, not a new edge. |

## Native numbers and their limits

{chr(10).join(table)}

These are only November 3/9 NIFTY request-complete windows. NIFTY_PARTIAL October 27 and SENSEX November 5/12 remain separate. The DD column is marked drawdown from the matching continuous wallet. Complete request windows are not complete observed quotes. No whole-year native profit or cross-module total follows. Every result includes fees and conditional bar-based fills, not broker cash. Normalized lots65/20, synthetic spread, bar-volume participation and missing depth/master/receipt timestamps remain limitations.

## Why more risk is not the missing ingredient

The wallet starts at ₹30,000 with a ₹10,000 daily full-premium-plus-fee cap. The inherited protected cash floor is ₹22,000, so opening usable risk is ₹8,000, not an instruction to spend ₹10,000. Full possible premium loss is reserved, additions are paid, daily risk is not recycled and 50% of realized positive profit is swept. Both protected and old permanent-drawdown controls are reported. Smaller continuous losses caused by later unaffordable entries do not establish better prediction. Larger size magnifies the same unproven expectancy.

All histories are exposed development data. Finite grids, a freeze and independent cash checks protect against coding error and undisclosed tuning; they do not undo repeated selection on these dates. A prospective test with a fixed source, honest executable fills and enough independent campaigns is still required. Further hindsight combinations cannot honestly be called a successor.
''')
    write('VERIFICATION35.md',f'''
# Verification and process record35

Primary source freeze1c30b62b3b4f4a34fa88ba71057ea24091dd0c77, after main completed34e7a472. Diagnostic adapter recovery4da7f85f8bcf6d156795c62f4ffa07c92133a1c6. Main source/receipts and all new source hashes are checked before and after the runs. No valid primary book was rescored for tuning.

16 mechanics/causality/default-off/restart/writer tests;38 complete reference books;168 count-only profile/cohort rows (95 funded,73 without funding). New primary score:425 book files,336new and89 copied byte-for-byte by hash. EN359 adds12 forecast specifications and12 bridge specifications,120 bridge day/model records, never another trading candidate.

All-file independent reconstruction:

```json
{__import__('json').dumps({k:v for k,v in ver.items() if k not in ('fresh_process',)},indent=2)}
```

Fresh-process complete-day comparisons:{len(ver['fresh_process'])}, across every extra trading/mechanics family,index and controller. Separate labels/cost/all-date calibration supplement:

```json
{__import__('json').dumps(sup,indent=2)}
```

Stress:{stress['arms']} arms across{stress['profiles']} own profiles, including controls. Arrival1/3/10/60seconds,joint delay,doubled spread,participation5%,unavailable exits and four polling phases. EN365 phase arms include full wallets under both controllers and all scenario paths; other stress arms are independently reset sessions. {stress['archive']['files']} score/stress/bridge files archived and restored bySHA256; archive{stress['archive']['bytes']}bytes,SHA256`{stress['archive']['sha256']}`. Finances/marks/wallets rebuilt rather than treating a process exit as proof.

Original failures remain in _local logs and COMMANDS35. Pre-freeze fixture/quoting/optional package probe failures had no scored effect. Post-freeze diagnostics35 exited1 on missing aggregated-minute noise13/cache13 opening metadata. Three complete bridge specifications and the original forecast diagnostic were retained unchanged. Versioned diagnostics35b adds only strictly lagged mandatory metadata, preserves source prices/signals and scores unfinished specifications. Its adapter checks and retained hashes were frozen in diagnostic-recovery-freeze35 before execution. Primary strategy/source/grid remained unchanged.

The independent checker shares original strategy/picker/fee primitives where disclosed; this is not independent broker execution validation. Python3.11.9 in sentinel-ml-venv, process-network-disabled, below-normal replay priority. The live engine's full test suite was not rerun: no runtime source changed. The checks above exercise the changed isolated research paths. No package installation or machine-service/config changes. No Production, normal F&O, E03.2, EN55, broker, Telegram, Docker, download/export, push or deployment action.
''')
    write('REPORT34_35.md',f'''
# Completed main15 plus seven after-learning expiry families

No reliable successor was found or promoted. The complete main wave EN344–EN358 and extra wave EN359–EN365 are implemented and checked. Main:68 parameter settings/78 contexts; extra:27 settings/31 contexts plus24 diagnostic comparisons. References and named controls are additional, not inflated counts of new strategies. All rules were frozen before their respective scores. The extra wave opened only after main acceptance and lessons were committed.

The strongest useful result is now a clearer failure diagnosis: the active EC2 book overpredicts short-term option continuation. Matching exits to its forecast horizon reduces old NIFTY losses but does not produce profit. The one-lot price-ceiling check shows a small-sample admission/price benefit; earlier moderate-profit management improves an existing winner. Neither establishes a repeatable new entry edge. Coherent replay clocks prevent off-phase management omissions from being mistaken for profitable latency behavior.

Read [LESSONS35](LESSONS35.md) for every extra family's disposition and figures, [LESSONS34](../2026-11-25-expiry-en344/LESSONS34.md) for the15 main families, and [INHERITANCE_UPDATE34_35](INHERITANCE_UPDATE34_35.md) for full reproduction and older-history navigation. All positive and failed comparisons are retained in RESULTS/YEAR/ANATOMY/COMPONENTS/TRADE_CASE files for both waves. FORECAST35 and BRIDGE35 distinguish future labels, resolution, admissions and conditional fills. CLOCK_PHASE35 includes actual inner-review counts and both full-wallet controllers.

Main acceptance:724 books,15 mechanics tests plus3 polling checks,82 fresh-process comparisons,802 primary/stress and78 polling files restored. Extra acceptance:425 books (336 new,89 hash-reused),16 mechanics tests,38 reference books,{len(ver['fresh_process'])} fresh-process comparisons,{stress['arms']} stress arms,{stress['archive']['files']} archived files restored. The1,149 primary book files include controls/reused references; they are not1,149 independent strategies or observations. See acceptance receipts for exact cash/fee/mark/source/label/wallet counts and preserved original failures.

Evidence:197 NIFTY/63 SENSEX old minute dates, all exposed; only November 3/9 request-complete native NIFTY windows; other native dates partial. Historical bar-based fills and normalized spread/lot assumptions are not live depth or fill proof. Research B, MG, S15, C10, L, P21, deployed E03.2 and EN55 are distinct books. No comparison here replaces a deployed strategy or establishes every-expiry profitability.

Wallet ₹30,000, maximum daily risk ₹10,000 subject to the inherited ₹22,000 protected cash floor and paid premium/fee reserves; both capital controllers retained. No borrowed funds, top-ups or implicit reuse of swept cash. Stops are modeled requests and may fail. Unresolved debit is never reported as a real exit or official settlement.

All work remains local in Dev. Main source freeze aed62334, checking dd6f5f79, main completion34e7a472, extra freeze1c30b62b, diagnostic recovery4da7f85f. The final result commit contains acceptance35.json and this report. Nothing pushed or deployed. Production and normal F&O untouched; no runtime, configuration or migration changes. The user's unrelated dirty files and documentation tails are preserved.
''')
    write('INHERITANCE_UPDATE34_35.md','''
# Complete continuation inheritance: main34 plus extra35

## Start here and recover all prior knowledge

Read applicable AGENTS.md and docs/SYSTEM_GUIDE.md, SYSTEM_CODE_ATLAS.md, NEXT_AGENT_PLAN.md and HANDOVER_CHECKLIST.md. Assess live behavior only from Production; all changes belong in Dev. Preserve unrelated Penny, SN, .gitignore and shared-document work. Do not push a branch containing other agents' local commits without the user's direction. Research is not permission to deploy or trade.

Read REPORT34_35.md, LESSONS35.md, VERIFICATION35.md and acceptance35.json first. Then read the neighboring main34 folder's INHERITANCE34.md, LESSONS34.md, CHECKER_NOTES34.md, IMPL34.md, PHASE0-34.md, RESULTS34.md, YEAR34.md, ANATOMY34.md, COMPONENTS34.md, TRADE_CASE34.md and acceptance34.json. Main34's inheritance links round32/33 INHERITANCE_UPDATE32_33.md and earlier successor handovers; follow those to the EN01–EN343 chain rather than trusting chat summaries. Plans remain next to results and frozen grids. Failed approaches and why they failed remain part of the inheritance.

## Current question and what was actually learned

The main 15 families completed before the seven extras opened. EC2 is active but negative gross and net historically. It predicts 1–4 minutes yet used an 8-minute lease. EN359/360 now separate forecast error from overholding: shorter holds help but the forecast remains overoptimistic. EN363 uses strictly prior-expiry amplitude calibration and mostly abstains; that is not active success. One-lot EN361 isolates size from price/admission effects. EN362/364 isolate early profit arming, giveback, parent/auxiliary management and shared capital. EN365 repairs isolated inner research clocks under shifted polls. It is not a finding about Production scheduler code.

Do not make another hindsight combination just because a two-date native total is higher. Preserve all four years, fees, gross/net, best-two-date removal, both controllers, missing/unaffordable/no-trade dates, latency and source/contract/admission/size/exit attribution. No new strategy qualifies. Fixed parameters or forward-in-time fits on previously inspected years remain exposed development evidence.

## Architecture and commands

Python: C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B. Work from this folder. offline35 disables process connects and DNS. round35 imports immutable run34 ancestry. families35 separates logical family, base source, parameter grid, named controls and comparator. Settings preserve source-family contracts. labels35 builds future endpoints only as labels; calibration requires training date < current date, independently checked in verify35/supplement35. hooks35 is disabled by default and owns deadline/profit/clock changes. run35 owns the single score, writer, index and source/settings/data receipt checks.

Main and extra scores are COMPLETE. Never rerun score, delete started markers or replace ledgers to improve results. ledger-index35.json has 425 files in _local/score35: 89 references copied by hash after whole-book parity, and 336 new files. freeze35.json binds original source, settings, labels, counts, tests and parent acceptance. ops-freeze35.json binds priority/environment/count operator helpers. Rule changes require a new separately registered wave; they do not belong in frozen source35.

For validation, use `python -B priority35.py verify35 main 1` only if verification is incomplete or a new concern warrants it. Checker checkpoints bind checker/data hashes. Check frozen sources with run35.verify_freeze(). report35.py renders all cells/dates/years/components without scoring. diagnostics35 is the preserved failed original; do not rerun its once-only main. `python -B diagnostics35b.py main` resumes only unfinished bridge specifications under diagnostic-recovery-freeze35.json, retaining three original complete outputs. supplement35 adds independent endpoint costs and all-date calibration, including abstentions. stress35 resumes complete atomic arms by specification/hash; archive creation is once-only. explain35/write_docs35 render checked explanations and inheritance; accept35 validates final artifacts. COMMANDS35.json records actual processes, including nonzero exits.

Native inputs are immutable Dev snapshots inherited from32, not live SQLite copies. Respect reserved/missing contracts/dates and prior download-skill receipts. This task made no provider calls, downloads or exports. Core: November3/9 NIFTY only; October27 NIFTY and November5/12 SENSEX are partial. Data provides bar observations, not real order-book queue/receipt timing. Lots65/20, spread and volume participation are normalized hypotheses. Do not relabel them as verified master/broker fills. There is no native P21 adapter. B is not deployed E03.2 or EN55.

## Timing, risk and correctness contracts

The ELAPSED clock services due native and 15-second management on the next eligible observed poll. It advances deadlines without replaying missed observations. Source clocks remain causal and independent. Pending exits/native safety have priority. Parent additions require an actual parent review, not an auxiliary-only fast tick. No duplicate review or add at the same index; restart state persists. One-second default bank/mark parity holds. ABSOLUTE controls intentionally retain original modulo fragility. CLOCK_PHASE35.md includes full wallets and inner-review counts. A row without funded trades cannot prove clock repair. An apparent gain from skipping a stop is not an edge.

Wallet30000, maximum daily risk10000, protected floor22000 means initial usable headroom8000. Use full premium plus buy and worst-case sell-fee reserves, whole lots, paid additions, immutable source contract/limit, shared attempts/quotas, no daily risk recycling, a50% profit sweep and both controllers. Unresolved exposure is full possible loss, separate from realized net and assumed settlement. Never invent a missing bid or reuse visible capacity. Forecast lambda is an amplitude multiplier in[0,1], not a probability, confidence score or leverage allowance. UNKNOWN abstains.

## Family/research discipline

Each family needs a falsifiable question, finite variants, matched and inert controls, activation counts before money, explicit acceptance, tests of every scoring arm and a committed code/data/settings freeze. One slot is not an unbounded optimizer. Cover disabled-by-default parity, future perturbation, the actual writer/worker, one/multiple lots, pending/open/restart state, missing quotes and fee/capital/clock/wallet checks. Score once. Rebuild fees, cash, marks, wallets and source/calibration arithmetic separately; disclose shared policy primitives. Rerun selected cases in fresh processes, stress all contexts and restore all archives by hash. Record aliases, no funds, unsupported and missing outcomes. Keep negative comparisons as well as winners.

Prior pitfalls: using a forecast at a different horizon from the hold; assuming a bid touch proves a queue fill; counting opposite pairs as directional skill; requiring fixed trade-count floors that sparse books cannot meet; defaulting missing reference fields to zero; calling selection on exposed dates unseen; changing the outer poll without inner clocks; confusing cash suppression with prediction; duplicating parent/auxiliary component keys; mixing unresolved debit with realized sales; restarting complete atomic stress files because another arm failed. Smoke output must contain counts only. Failed receipts and versioned corrections remain immutable.

## State and promotion

No Production, normal F&O, E03.2, EN55, runtime, configuration or migration changes. Local Dev commits only; no push or deployment. Main source freeze aed62334, checks dd6f5f79, main completion34e7a472; extra freeze1c30b62b; diagnostic recovery4da7f85f. The final result identity is the Git commit containing acceptance35.json: find it with Git log rather than hard-coding a future hash. Large ledgers, labels and archives remain local and hash-indexed. All text tables and failed comparisons are tracked. REPORT_ARTIFACTS35.json identifies large derived arrays. Archives were restored and checksums verified.

Before any implementation commit, update the guide, plan, handover and research register; regenerate the atlas and verify documentation immediately after the commit. doc_cycle.py in round279/_local can stage prefixes over committed tails without overwriting other agents' dirty tails; read it before use. Never stage the whole repository. No rollout is authorized. Research rollback means stop using the new hooks while preserving evidence. Forward testing and new data need their own clearly defined task, not implicit live promotion.
''')
    write('README.md','''
# EN359–EN365:seven after-learning expiry families

Read REPORT34_35.md, LESSONS35.md, INHERITANCE_UPDATE34_35.md and acceptance35.json. No new successor qualifies. All work is local Dev research, not pushed or deployed.

PLAN35.md, grid35.json and freeze35.json define the finite questions/settings. PHASE0-35.md, test35.json and parity35.json bind pre-money gates. RESULTS35.md, YEAR35.md, ANATOMY35.md, COMPONENTS35.md and TRADE_CASE35.md retain every cell and failed comparison. FORECAST35.md, BRIDGE35.md, CALIBRATION35.md and CLOCK_PHASE35.md explain predictions, execution resolution, abstentions and timing. VERIFICATION35.md and COMMANDS35.json preserve actual checks and exits. The main15 evidence is next door in2026-11-25-expiry-en344. Large _local ledgers, labels and archives remain hash-indexed; REPORT_ARTIFACTS35.json indexes derived report arrays.
''')
    write('BANNER_COMPLETE35.md',f'''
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

Extra16 tests,38 reference books,{len(ver['fresh_process'])} fresh-process checks, all425 financial
rebuilds, independent forecast/label/all-date calibration,{stress['arms']} stress arms,
{stress['archive']['files']} archived files restored. Original diagnostic adapter failure preserved;
version35b retains3 complete bridges and adds mandatory lagged metadata only.
Main acceptance unchanged; full failure/anatomy/command/archive evidence retained.

Wallet30000/day risk10000 subject to22000 protected floor, both controllers,
paid premiums/fees and sweep. Native core only Nov3/9 NIFTY; other cohorts partial.
Nothing pushed/deployed; Production, normal F&O, E03.2, EN55, runtime/config/migrations
untouched. Other dirty files/shared tails preserved; atlas315 unchanged.
Remaining: untouched prospective evidence is still needed before promotion;
no unfinished implementation or verification in this authorized research wave.
''')
    print('DOCS35 WRITTEN')


if __name__=='__main__':main()
