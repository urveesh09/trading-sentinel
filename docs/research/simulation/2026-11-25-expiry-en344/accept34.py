"""Completion gate for main research;never runs strategy scores."""
import hashlib,platform,sys,zipfile
import run34 as Q


def main():
    Q.verify_freeze();receipts={}
    for name in ('test34','parity34','source-audit34','phase0-34','activation34','input34','polling-test34',
                 'completed34','verification34b','source-post34b','checker-recovery34b','fresh-extra34','stress34','polling34b','polling-test34b','component-report34b'):
        p=Q.HERE/(name+'.json');assert Q.R.read(p)['status']=='PASS',name;receipts[p.name]=Q.R.sha(p)
    frozen=Q.R.read(Q.HERE/'supplement-freeze34.json')
    for name,h in dict(frozen['source'],**frozen['receipts']).items():assert Q.R.sha(Q.HERE/name)==h
    poll=Q.R.read(Q.HERE/'polling-freeze34b.json')
    for name,h in poll['source'].items():assert Q.R.sha(Q.HERE/name)==h
    assert Q.R.sha(Q.HERE/'polling-test34b.json')==poll['test']
    for name in ('summary34.json','attribution34.json','daily34.json','components34.json','screens34.json',
                 'development-screen34.json','component-differences34.json','factorial34.json','input-funnel34.json',
                 'components34b.json','settlement-separation34.json',
                 'LESSONS34.md','COMPONENTS34.md','VERIFICATION34.md','README.md','ANATOMY34.md'):
        assert (Q.HERE/name).is_file(),name
    ix=Q.R.read(Q.HERE/'polling-index34b.json');archive=Q.HERE/'_local/polling34b.zip';restore=Q.HERE/'_local/restore-polling34b'
    assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for item in ix.values():
            p=Q.HERE/'_local/polling34b'/item['file'];assert Q.R.sha(p)==item['sha256'];z.write(p,item['file'])
    with zipfile.ZipFile(archive) as z:
        for item in ix.values():
            p=restore/item['file'];p.write_bytes(z.read(item['file']));assert Q.R.sha(p)==item['sha256']
    runtime=[p for p in Q.R.git('diff','--name-only','38620946','HEAD').splitlines() if not p.startswith('docs/')]
    assert not runtime,runtime
    delivered={p.name:Q.R.sha(p) for p in Q.HERE.iterdir() if p.is_file() and p.name!='acceptance34.json'}
    verification=Q.R.read(Q.HERE/'verification34b.json');stress=Q.R.read(Q.HERE/'stress34.json')
    Q.R.atomic(Q.HERE/'acceptance34.json',dict(status='PASS',scope='Main15families development evidence only',
        families=15,parameter_cells=68,primary_context_cells=78,profiles=len(Q.REG),
        scored_files=len(Q.R.read(Q.HERE/'ledger-index34.json')),tests=15,polling_mechanics_checks=3,
        independent_reconstruction=verification,fresh_process_reruns=len(verification['fresh_process'])+len(Q.R.read(Q.HERE/'fresh-extra34.json')['rows']),
        main_archive=stress['archive'],polling_archive=dict(files=len(ix),sha256=Q.R.sha(archive),all_restored=True),
        receipts=receipts,deliverables=delivered,source_freeze='aed623347b31a111b258773de90d091b3dd91c14',
        python=sys.version,executable=sys.executable,platform=platform.platform(),
        state='DEV_LOCAL_ONLY_NOT_PUSHED_NOT_DEPLOYED',production_edited=False,runtime_source_changes=runtime,
        formal_significance=False,live_qualified=False,financial_strategy_rescores=0,
        reporting_recovery='Frozen component renderers retained;components34b reconciles unresolved debit separately',
        additional_slots='CLOSED until this receipt and main lessons reviewed'))
    print('MAIN34 ACCEPTANCE PASS')


if __name__=='__main__':main()
