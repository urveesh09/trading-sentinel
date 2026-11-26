"""Final completion gate;validates evidence,never runs financial scores."""
import platform,sys
import run35 as Q


def main():
    Q.verify_freeze();receipts={}
    for name in ('test35','parity35','phase0-35','activation35','label-input35','completed35','diagnostics35',
                 'verification35','stress35','supplement35','explanation35','diagnostic-recovery-freeze35'):
        p=Q.HERE/(name+'.json');assert Q.R.read(p)['status']=='PASS',name;receipts[p.name]=Q.R.sha(p)
    op=Q.R.read(Q.HERE/'ops-freeze35.json')
    for name,h in op['source'].items():assert Q.R.sha(Q.HERE/name)==h,name
    assert Q.R.sha(Q.HERE/'activation35.json')==op['activation']
    assert Q.R.sha(Q.HERE/'environment35.json')==op['environment']
    rec=Q.R.read(Q.HERE/'diagnostic-recovery-freeze35.json')
    assert Q.R.sha(Q.HERE/'diagnostics35b.py')==rec['source']
    assert Q.R.sha(Q.HERE/'forecast-diagnostic35.json')==rec['original_forecast']
    for item in rec['adopted'].values():assert Q.R.sha(Q.HERE/'_local/bridge35'/item['file'])==item['sha256']
    for name,folder in [('ledger-index35.json','score35'),('stress-index35.json','stress35'),('bridge-index35.json','bridge35')]:
        for item in Q.R.read(Q.HERE/name).values():assert Q.R.sha(Q.HERE/'_local'/folder/item['file'])==item['sha256']
    required=['REPORT34_35.md','LESSONS35.md','VERIFICATION35.md','INHERITANCE_UPDATE34_35.md','README.md',
        'RESULTS35.md','YEAR35.md','ANATOMY35.md','COMPONENTS35.md','TRADE_CASE35.md','FORECAST35.md',
        'BRIDGE35.md','CALIBRATION35.md','CLOCK_PHASE35.md','summary35.json','screens35.json','COMMANDS35.json','BANNER_COMPLETE35.md']
    for name in required:assert (Q.HERE/name).is_file(),name
    commands=Q.R.read(Q.HERE/'COMMANDS35.json');assert commands['status']=='PASS'
    expected={'score35-process.json','report35-process.json','diagnostics35b-process.json','verify35-process.json',
        'stress35-process.json','supplement35-process.json','explain35-process.json','write-docs35-process.json','write-docs35-current-process.json'}
    seen={}
    for item in commands['processes']:
        if item['file'] in expected:seen[item['file']]=item['exit_code']
    assert set(seen)==expected and all(v==0 for v in seen.values()),seen
    screens=Q.R.read(Q.HERE/'screens35.json')['rows'];assert not any(r['development_lead'] or r['live_qualified'] for r in screens)
    artifacts={}
    for name in ('daily35.json','components35.json','attribution35.json'):
        p=Q.HERE/name;assert p.is_file()
        artifacts[name]=dict(sha256=Q.R.sha(p),bytes=p.stat().st_size,location='LOCAL_REPORT_ARTIFACT',regenerate='report35.py')
    Q.R.atomic(Q.HERE/'REPORT_ARTIFACTS35.json',dict(files=artifacts,raw_archive='stress35.json;acceptance35.json',
        scope='Large derived arrays remain local and hash-indexed;all positive and failed comparison tables retained in Git'))
    stress=Q.R.read(Q.HERE/'stress35.json');archive=Q.HERE/'_local/ledgers35.zip'
    assert Q.R.sha(archive)==stress['archive']['sha256'] and archive.stat().st_size==stress['archive']['bytes']
    runtime=[p for p in Q.R.git('diff','--name-only','386209465917700375815e3eb01262473dcb329a','HEAD').splitlines() if not p.startswith('docs/')]
    assert not runtime,runtime
    ver=Q.R.read(Q.HERE/'verification35.json');delivered={p.name:Q.R.sha(p) for p in Q.HERE.iterdir() if p.is_file() and p.name!='acceptance35.json'}
    Q.R.atomic(Q.HERE/'acceptance35.json',dict(status='PASS',scope='Main15 plus7after-learning families completed;no new successor qualifies',
        families=7,main_families=15,extra_parameter_settings=27,extra_primary_context_cells=31,diagnostic_comparisons=24,
        profiles=len(Q.REG),primary_files=425,new_primary_files=336,hash_reused_primary_files=89,tests=16,reference_books=38,
        independent_reconstruction={k:v for k,v in ver.items() if k!='fresh_process'},fresh_process=len(ver['fresh_process']),
        stress=stress,supplement=Q.R.read(Q.HERE/'supplement35.json'),receipts=receipts,deliverables=delivered,
        source_freeze='1c30b62b3b4f4a34fa88ba71057ea24091dd0c77',diagnostic_recovery='4da7f85f8bcf6d156795c62f4ffa07c92133a1c6',
        main_acceptance_sha256=Q.R.sha(Q.R.P34/'acceptance34.json'),primary_strategy_rescores=0,
        python=sys.version,executable=sys.executable,platform=platform.platform(),
        state='DEV_LOCAL_ONLY_NOT_PUSHED_NOT_DEPLOYED',production_edited=False,runtime_source_changes=runtime,
        formal_significance=False,live_qualified=False,remaining_authorized_implementation=0))
    print('ACCEPTANCE35 PASS;all authorized research work complete')


if __name__=='__main__':main()
