"""Bind completed evidence and reporting corrections;no additional financial score."""
from pathlib import Path
import hashlib,importlib.metadata,platform,sys,zipfile
import run33 as R


def main():
    R.verify_freeze();r32=R.P32;r33=R.HERE
    receipts={}
    for folder,names in [(r32,['test32','input32','parity32','source-events32','source-fits32','completed32','verification32','stress32']),
                         (r33,['test33','completed33','verification33','stress33','report-recovery33'])]:
        for name in names:
            p=folder/(name+'.json');z=R.V.read(p);assert z['status']=='PASS',(folder.name,name)
            receipts[folder.name+'/'+p.name]=R.V.sha(p)
    archives=[]
    for folder,rnd in [(r32,32),(r33,33)]:
        score=R.V.read(folder/f'ledger-index{rnd}.json');stress=R.V.read(folder/f'stress-index{rnd}.json')
        files={f'score{rnd}/'+v['file']:v['sha256'] for v in score.values()}
        files.update({f'stress{rnd}/'+v['file']:v['sha256'] for v in stress.values()})
        archive=folder/f'_local/ledgers{rnd}.zip';receipt=R.V.read(folder/f'stress{rnd}.json')['archive']
        assert R.V.sha(archive)==receipt['sha256']
        with zipfile.ZipFile(archive) as z:
            assert set(z.namelist())==set(files)
            for rel,h in files.items():
                assert R.V.sha(folder/'_local'/rel)==h
                assert hashlib.sha256(z.read(rel)).hexdigest()==h
                assert R.V.sha(folder/'_local'/f'restore{rnd}'/rel)==h
        archives.append(dict(round=rnd,files=len(files),sha256=receipt['sha256'],bytes=archive.stat().st_size))
    assert len(R.OWN)==19 and sum(c.kind=='CELL' for c in R.Q.REG.values())==62
    assert all(not z['qualified'] for z in R.V.read(r32/'screen32.json')['rows'])
    assert all(not z['qualified'] for z in R.V.read(r33/'diagnostics33.json')['rows'])
    env=dict(captured='POST_SCORE_DISCLOSURE',python=sys.version,executable=sys.executable,platform=platform.platform(),packages={})
    for package in ('numpy','pandas','scipy','scikit-learn'):
        try:env['packages'][package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:env['packages'][package]='NOT_INSTALLED'
    R.V.atomic(r33/'environment32_33.json',env)
    reports={}
    for folder in (r32,r33):
        for p in folder.iterdir():
            if p.is_file() and p.name not in ('acceptance32_33.json',):reports[folder.name+'/'+p.name]=R.V.sha(p)
    runtime_changes=[p for p in R.V.git('diff','--name-only','311835552ff1b08d069d5fd8836a937ee1203984','HEAD').splitlines() if not p.startswith('docs/')]
    assert not runtime_changes,runtime_changes
    R.V.atomic(r33/'acceptance32_33.json',dict(status='PASS',scope='Authorized expiry research implementation only;not strategy qualification',
        primary_families=10,extra_learning_families=5,primary_cells=62,extra_cells=19,scored_files=507,fresh_process_reruns=60,
        archives=archives,receipts=receipts,deliverables=reports,qualified=False,formal_significance=False,
        source_freeze32='65fafcdd8e198b56b52e34491032927c748650a9',source_freeze33='ffcb54128d2b82620694779d3a2fa2130350fd2d',
        state='DEV_LOCAL_ONLY_NOT_PUSHED_NOT_DEPLOYED',production_edited=False,runtime_source_changes=runtime_changes,
        score_strategy_rescores=0,reporting_recovery='Frozen33 renderer retained;33b corrects only isolated diagnostic selection boundary',
        limitations=['All history exposed','Native NIFTY two request-complete proxy sessions','Other native cohorts partial',
            'Unsupported older-year seconds/morning and native P21 unavailable','No verified dated master/depth/receipt times',
            'Normalized lot/spread/bar-volume assumptions;not broker fills','Post-score environment and descriptive helper chronology disclosed']))
    print('ACCEPTANCE32_33 PASS:15families/81cells/507scores/588restoredfiles;no qualification/push/deploy')


if __name__=='__main__':main()
