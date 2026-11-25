"""Render completed main evidence;refuse completion wording before all checks."""
from pathlib import Path
import json
import run34 as Q


def write(name,lines):
    (Q.HERE/name).write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')


def main():
    required=('verification34b','source-post34b','stress34','polling34b','component-report34b')
    receipts={n:Q.R.read(Q.HERE/(n+'.json')) for n in required}
    assert all(r['status']=='PASS' for r in receipts.values())
    ss=Q.R.read(Q.HERE/'summary34.json')['rows'];idx={
        '|'.join(r[k] for k in ('config','lane','index','controller')):r for r in ss}
    def row(cid,lane='MINUTE',und='NIFTY',ctl='PRIMARY'):return idx['|'.join((cid,lane,und,ctl))]
    checks=Q.R.read(Q.HERE/'development-screen34.json')['rows'];assert not any(r['development_lead'] for r in checks)
    ver,post,stress,poll=(receipts[n] for n in required[:4])
    fresh_count=len(ver['fresh_process'])+len(Q.R.read(Q.HERE/'fresh-extra34.json')['rows'])
    lines=['# Main fifteen families: EN344–EN358','','All fifteen implemented:68 finite parameter settings,78 primary contexts,130 profiles including controls/references. One primary score produced724 book files. No development lead passes the registered screen;no live successor is qualified.','',
        'Everything is exposed development evidence. Native NIFTY has onlyNov3/9 request-complete windows,not a complete observed feed. Oct27 NIFTY and Nov5/12 SENSEX stay separate partial cohorts. The minute panel is197 NIFTY and63 SENSEX dates. NormalF&O,shippedE03.2/EN55 and Production are untouched.','',
        '## Useful results,after fees','','| Book/cohort | Ordinary net | Adverse net | Ordinary marked DD | Ordinary2026 | Ordinary without besttwo dates |','|---|---:|---:|---:|---:|---:|']
    for cid,lane in [('REF34:B','MINUTE'),('EN344:0004','MINUTE'),('EN356:0002','MINUTE'),('REF34:B','SECOND'),('REF34:S15','SECOND'),('REF34:MG','SECOND'),('EN352:0004~MG','SECOND'),('EN356:0001','SECOND'),('EN358:0008','SECOND')]:
        r=row(cid,lane);a,o=r['continuous']['adverse'],r['continuous']['ordinary'];io=r['independent']['ordinary']
        lines.append(f"| {cid}/{lane} | {o['P']} | {a['P']} | {o['dd']} | {o['y2026']} | {io['without_top2']} |")
    lines += ['',
        'The table uses continuous own-cash net,with independent-session tail removal explicitly in the last column. Native2026 equals its two-date total;it is not a full2026 estimate. Each index is a separate wallet experiment,not a combined system account. Native zero after besttwo removal is algebra from two dates,not robustness.','',
        '## Why more activity did not solve the problem','',
        'EC2 trades189/197 NIFTY dates and365 campaigns in independent sessions. It loses45732.80 after18832.55 fees;gross is already negative26900.25. Thus neither inactivity nor fees alone explains failure. A cost-paying model prediction is not evidence that the option will subsequently move enough. The controller reduces the continuous loss to7640.40 by limiting later usable exposure;that is survival,not a newly profitable entry edge. Read all independent and continuous years inYEAR34.','',
        'B itself remains concentrated:36885.32 ordinary net becomes−3309.32 after its besttwo dates are removed. Its2025 is−2692.67. SENSEX minute B is−1569.77. Beating a small native sample does not resolve these weaknesses.','',
        '## Family-by-family lessons','',
        '| Family | Finding |','|---|---|',
        '| EN344 | New cost crossings create activity,but EC2 loses in every historical year before continuous risk suppression. Prediction calibration is the missing validation. |',
        '| EN345 | Core native ceiling cells tie at2729.63 ordinary/2552.34 adverse. Against EC2 ordinary falls while DD improves;limit reserve can also change quantity,so this is not yet a pure execution gain. |',
        '| EN346 | Best early variant has1052.87 ordinary but−481.73 adverse on onlyeight funded old dates;no robust entry source. |',
        '| EN347 | A controlled renewed setup remains losing. |',
        '| EN348 | Accepted shock repair remains losing;not evidence that fading all impulses works. |',
        '| EN349 | Some positive totals are outweighed by roughly12k DD,negative2026 and negative tail-removed net. |',
        '| EN350 | Direction/common premium decomposition does not produce a profitable historical book. |',
        '| EN351 | More model-triggered activity is losing;TEN/THIRTY controls also change disagreement size,an explicitly disclosed confound. |',
        '| EN352 | NET0.5R arms protect one MG winner earlier:166.28→653.72/663.45 ordinary. More persistence hurts B on its one funded core campaign. |',
        '| EN353 | Giveback after the doubling arm adds no core default gain;delayed/polled paths can differ. |',
        '| EN354 | The strongest thesis exit does not improve NIFTY B;unknown/late consensus cannot rescue wrong entries. Existing stops remain operational. |',
        '| EN355 | Fresh post-bank reloads do not help;best historical variant loses737.45 relative to B. |',
        '| EN356 | EC2 auxiliary improves the two-date native book to3907.61 ordinary,DD538.99,but lowers full-history net and raises DD. Never promote the native gain alone. |',
        '| EN357 | The four rankings give identical core gains. Observed competing cues do not establish a useful learned selector. |',
        '| EN358 | S15 parent plus MG gives2476.00 ordinary/2229.23 adverse. The complete factorial and idle controls are retained;this is two-date composition,not all-year proof. |','',
        '## Execution is still a constraint','',
        'At three-second arrival,the MG early-arm gain over its baseline disappears;at ten seconds some books fund nothing. Zero trades are not zero-risk profitable execution. Polling can alter which orders fill and which campaign slots remain available:MG and the earlier-arm version exchange their relative ranking across phases. These stresses are stateful books,not a better/worse price pasted onto an unchanged trade list. See execution-decomposition34 and polling-index34b.','',
        'Important clock limitation:34b latches the outer policy loop,but inherited native decisions/additions and fast overlays still contain exact-minute/exact15-second checks. Offset phases can miss those inner checks. The phase outcomes therefore expose implementation fragility;they are not clean latency estimates for an elapsed-time scheduler. The three polling tests establish outer service/clocks/finance,not inner cadence equivalence. Primary one-second books hit the declared boundaries and are unchanged. A separately registered clock-coherence family is warranted;do not silently rewrite these stresses. This is isolated research code,not evidence about Production scheduling.','',
        '## Verification and disclosed failures','',
        f"15 mechanics tests and3 polling mechanics checks pass.23 complete reference books reproduce. The pre-money source checker matched7950 maps/30869 cues;the post-score checker matched{post['maps']} actual-budget maps/{post['events']} cues. All{ver['files']} primary files financially reconcile,with{fresh_count} fresh-process record checks. Stress covers78 primary contexts;{stress['archive']['files']} primary/stress files restore by hash. All78 polling files are independently rechecked and separately archived by acceptance34.",'',
        'The original random-side fit checker used the source horizon instead of its two-minute diagnostic;the original post-audit omitted a comprehension loop. Both failures are retained and narrowly fixed in34b checking modules. Primary strategies/results were not rerun. The component34b table separates unresolved premium debit;all52496 primary campaign rows happen to be resolved,so this changes no current result.','',
        'The original stress run exited1 at the893MiB/900MiB memory guard. stress34b adopts complete atomic files by hash and full finance reconstruction,including any identified complete orphan,and scores only missing cells. It does not replace a bad result or rescore a primary strategy. The unrun polling prototype and failed nonstarvation tests are retained;the versioned corrected stress latches each due read to the next sample.','',
        '## Navigation','',
        'RESULTS34/YEAR34:all profiles and controllers;ANATOMY34:every failed/changed comparison;PHASE0-34:pre-money activation;COVERAGE34:date/input funnel;COMPONENTS34:fees/exposure/interactions;TRADE_CASE34:good and bad native cases;VERIFICATION34:commands/limits/recovery;INHERITANCE34:how to continue without rewriting evidence. Native outcomes are normalized OHLC/spread/volume proxies with no verified broker depth,receipt times or dated lot master.','',
        'Source freeze aed62334;checking/polling supplement dd6f5f79. Dev local only;no push,deployment,provider calls,exports or runtime changes. Extra slots may open only after this main completion gate and its lessons are reviewed.']
    write('LESSONS34.md',lines)
    write('COMPONENTS34.md',['# Component and capital ledger34','',
        'Use components34b.json for campaign gross,fees,realized net and separately labelled unresolved premium debit. Every day reconciles to the integer cash ledger;all primary campaigns resolved,so no debit correction changes a scored total.','',
        'component-differences34 distinguishes EXIT_ONLY,SIZE_OR_ADD,CONTRACT_OR_ADMISSION,BUY_PRICE_OR_CLOCK and added/removed winners/losers. The older inherited anatomy bucket named resized is broader;do not call it a quantity change without checking actual buys.','',
        'factorial34.json saves all eight fixed EN358 cells and all seven signed main/interaction effects per model/controller/cohort. Idle reservation and native references stay in RESULTS34. Multiple equal outcomes are aliases,not independent discoveries.','',
        'execution-decomposition34.json reconciles3620 ordinary/adverse/delay contrasts into common-campaign changes,exclusive admissions and removed reference admissions. A higher adverse total may result from a refused loser. No such gain is automatically attributed to tighter spreads.','',
        'Both PRIMARY protected cash and LEGACY brakes are reported for sizing/reload/composition and matched controls. No top-ups,borrowed money or vault recycling. Thirty-thousand opening wallet,ten-thousand maximum day premium/fee authorization. Actual usable allowance and whole-lot affordability can be lower. A stop is not the full-loss bound;premium/fee reservation is.','',
        'The inherited protected floor begins at22000,so initial usable headroom is8000 despite the10000 ceiling. The floor can leave a positive but too-small allowance to buy one whole lot:halted=0 and zero2026trades can therefore coexist. Independent fresh-session books and chronological own-cash books are both retained;never disguise this suppression as a better entry signal.','',
        'All detailed arrays remain local and hash-indexed;see REPORT_ARTIFACTS34.json and reproducible report scripts. They are not additional simulations or a combined NIFTY/SENSEX account.'])
    write('VERIFICATION34.md',['# Verification34','',
        f"Mechanics15;polling3;reference books23;pre-money source maps7950;post-score maps{post['maps']}. Primary reconstruction:{json.dumps({k:v for k,v in ver.items() if isinstance(v,(int,float))},sort_keys=True)}.",'',
        f"Fresh processes:{fresh_count}. Stress reconstruction:{json.dumps(stress['reconstruction'],sort_keys=True)}. Main archive files:{stress['archive']['files']};SHA:{stress['archive']['sha256']}.",'',
        'Successful commands:run34.py score3;report34.py;delivery34.py;components34b.py;execution34.py;trade_cases34.py;source_audit34b.py post;verify34b.py1;stress34b.py;polling34b.py. Full scoped process receipts are inCOMMANDS34.json;all attempt logs are retained under_local. Full runtime engine/agent suites were not rerun because no runtime source changed.','',
        'Failed originals are not relabelled clean exits. Checker generation and exact substitutions are inmake_checkers34b.py/checker-recovery34b.json. Stress memory recovery is instress34.json,including hashes of adopted outputs and newly scored missing cells. No primary strategy rescore.','',
        'Shared boundaries:original picker,fee specification,policy/risk primitives and data adapters are reused. Separately written paise finance/marks/wallet and source-state/least-squares reconstruction do not make this a wholly independent market simulator. No receipt proves broker fills or profitability.','',
        'Production was not edited or operated. No Docker,broker,Kite/Breeze,Telegram,download/export or deployment action. Platform/package identities and actual source hashes are in the freeze and acceptance receipts. The atlas still has315runtime modules.'])
    write('README.md',['# EN344–EN358','',
        'Start withLESSONS34.md,thenINHERITANCE34.md. Read the immutable proposal in../2026-11-25-expiry-en344-plan andPLAN34/IMPL34 for the executable interpretation.','',
        'Main15families/68settings/78contexts completed. No registered development lead or qualified successor. The largest native gains have onlytwo request-complete NIFTY dates;all other native cohorts are partial.','',
        'Primary source freeze:aed62334;versioned checking/polling source:dd6f5f79. Raw/large score artifacts remain under_local and in hashed archives,with report-only arrays indexed inREPORT_ARTIFACTS34.json. Acceptance is research completion,never permission to deploy.'])
    write('INHERITANCE34.md',['# Complete continuation inheritance34','',
        'Read AGENTS.md and the four root guides first. Assess live behavior from Production;all changes are in Dev. Never overwrite the dirty Penny/SN/shared documentation work. Do not push the branch or its unrelated history. No live strategy was changed by this work.','',
        '## Read in this order','',
        '1. LESSONS34 and this file.','2. ../2026-11-25-expiry-en344-plan/PLAN,FAMILIES34,CONTRACT34,PROTOCOL34.','3. PLAN34,IMPL34,CHECKER_NOTES34,PHASE0-34,COVERAGE34.','4. RESULTS34,YEAR34,ANATOMY34,COMPONENTS34,TRADE_CASE34 and all receipts.','5. ../2026-11-25-expiry-en339/INHERITANCE_UPDATE32_33.md. It links the earlier inheritance and all prior rounds;use it to trace EN01 onward rather than trusting a chat summary.','6. ../2026-11-25-expiry-en339/REPORT32_33,TRADE_CASE32_33 and older COMPONENTS/ANATOMY/LESSONS ledgers.','',
        '## Architecture and reproduction','',
        'round34 imports immutable round33/32 ancestry. families34 has the68-cell finite grid,context expansion,settings templates and named controls. economics34 computes actual-contract causal fits,costs and price ceilings. sources34 owns episode state independent of fills. hooks34 owns role quotas,armed exits,reload and immutable j/limit handling. engine34 is generated from engine32 with five asserted extension groups. Never patch an old frozen ancestor.','',
        'run34 binds code,data,settings,counts and receipts. Main score is complete:never runscore again or delete started/completed/index files. Its index has724books. Tests prove complete references and state/mechanics;they do not prove earnings. Versioned checker/report fixes preserve originals. Fresh/reconstructed results and archives are the authority.','',
        'Python:C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe -B. Work from this folder for run/report/check scripts. Native DB is the sealed Dev snapshot inherited from round32,not a live SQLite main file. No vendor calls or merges of overlapping revisions. INPUT34 binds exact archives and old input receipt. Native P21 is unsupported;B is not a renamed deployedE03.2 orEN55.','',
        'Full old-minute panel197/63;native coreNov3/9 NIFTY only;partialOct27/Nov5/12 separate. Metadata/request completion is not full observed coverage. No actual depth,queue position,official dated master or receipt timestamp proof. Lot65/20,spreads and participation are declared normalized bar assumptions. Do not present native2026 totals as a whole-year estimate.','',
        '## What the next agent must learn','',
        'Do not merge EC2 into a portfolio because two recent dates win:it loses45732.80 on the historical independent book,including negative gross. The strongest positive mechanism is earlier net-profit arming forMG,but it affects one winner and can cut a larger polled winner. Giveback and timing need matched-entry/cash contrasts,not a best-total ranking. A price ceiling changes reserve and possibly quantity;isolate those effects. Source forecasts require causal out-of-day calibration before their numerical edge is trusted.','',
        'Keep B/S15/MG/C10/L/P21 distinct,report fees/gross/net and besttwo-date removal,all requested dates and both controllers. A low continuous loss from unaffordable later entries is capital suppression,not a better forecast. Shared source pools need idle and standalone controls. The four selector results are not four independent confirmations.','',
        '## Family protocol','',
        'Each family is a finite set of falsifiable contrasts,not one lucky attempt or an unbounded optimizer. Freeze inputs,code,effective settings,controls,source eligibility and decisions after counts/mechanics but before money. Counts may reveal a coding impossibility;retain any correction. Do not modify a threshold after looking at its return. Use source episodes independent of whether a previous order filled. UNKNOWN is notzero or agreement. Contract IDs,source clocks,original limits and risk consumed stay explicit.','',
        'Default-off full-reference parity;future perturbation;actual writer/worker;pending/open/restart;one/multilot;quote/missing/capacity;all supported arms. Score once,then independently rebuild finance/marks/wallet and every new raw source. Stress every primary context,including failed fills,nonfills,poll phases,delays,spread/capacity and no-exit. Save both winners and failed comparisons. Use descriptive whole-date intervals;all these dates are exposed and no formal/live qualification follows.','',
        'Additional5–7slots were CLOSED through main completion. Open only a separately written/frozen finite plan tied to checked main lessons. Never replace main registered outcomes with the later best variant. New testing on the same dates remains development,including forward-in-time algorithmic fits. Untouched future evidence is still required.','',
        '## Commit ritual and recovery','',
        'Before each implementation commit:update guide/active plan/handover/research register with accurate state and remaining work;regenerateatlas if source declarations change. The local doc_cycle helper stages a new prefix over the committed tails while preserving unrelated working tails;useverify immediately after every commit. Nevergit add the whole repo. Keep large_local archives out ofGit;recordSHA and restore all files.','',
        'Original failures are retained:wrong test IDs before freeze,stopped count-only attempts,random-side diagnostic checker,post-source comprehension,unresolved component reporting and shifted polling-clock prototype. stress34 first exited at the memory guard;34b rechecks/adopts complete atomic files and scores only absent cells. Do not describe these as clean exits or strategy rescoring. Final acceptance binds actual receipts and states local-only/not deployed.'])
    bulk={}
    for name in ('daily34.json','components34.json','components34b.json','attribution34.json',
                 'component-differences34.json','execution-decomposition34.json','settlement-separation34.json'):
        p=Q.HERE/name;bulk[name]=dict(bytes=p.stat().st_size,sha256=Q.R.sha(p),location='LOCAL_REPORT_ARTIFACT',
            regenerate='report34.py;delivery34.py;components34b.py;execution34.py')
    Q.R.atomic(Q.HERE/'REPORT_ARTIFACTS34.json',dict(files=bulk,raw_archives='stress34.json and acceptance34.json',
        purpose='Keep large derived ledgers local,hash-indexed and regenerable;all tables/failed comparisons remain available'))
    print('MAIN34 DOCUMENTS COMPLETE')


if __name__=='__main__':main()
