"""Read-only decomposition of committed round14 evidence; no strategy scoring."""
from pathlib import Path
import json,subprocess,sys

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'2026-11-21-expiry-en161'
sys.path.insert(0,str(PRIOR))
import run14 as R

def small(a):
    return dict(independent=a['metrics'],wallet={s:{k:v for k,v in w.items() if k!='days'} for s,w in a['wallet'].items()},
                entry_delay_net=round(sum(d['net'] for d in a['entry_plus1']),2),
                sell_delay_net=round(sum(d['net'] for d in a['sell_plus1']),2) if a['sell_plus1'] is not None else None)

def main():
    R.verify_freeze(); index=R.read(PRIOR/'ledger-index14.json'); records=R.Records(index)
    commit='557115e740e3e1afab412164667792014bd4fa6b';root=HERE.parents[3]
    inputs={}
    for n in ('verification14.json','verification-marks14.json','verification-activity14.json','verification-aux14.json','verification-model-support14.json','verification-final14.json'):
        assert R.read(PRIOR/n)['status']=='PASS';inputs[n]=R.sha(PRIOR/n)
    for n in (*inputs,'ledger-index14.json','archive14.json'):
        rel=(PRIOR/n).relative_to(root).as_posix()
        committed=subprocess.check_output(['git','show',commit+':'+rel],cwd=root)
        assert committed.replace(b'\r\n',b'\n')==(PRIOR/n).read_bytes().replace(b'\r\n',b'\n'),n
    assert R.sha(PRIOR/'ledgers14.json.gz')==R.read(PRIOR/'archive14.json')['sha256']
    keys=('EN163:0008|NIFTY','EN163:0008:LONG|NIFTY','EN163:0008:PREMIUM|NIFTY','EN163:0008:PEAK|NIFTY','REF:N_ONE|NIFTY',
          'EN166:0004|SENSEX','EN166:0004:NO_PREMIUM|SENSEX','EN166:0004:RANDOM_STRIKE|SENSEX','EN166:0004:NATIVE_DIRECTION|SENSEX',
          'EN163:0008|SENSEX','REF:N_ONE|SENSEX','EN162:0006:SHARED|NIFTY','EN162:0006|NIFTY','EN162:0006:EARLY_ONLY|NIFTY','REF:S|NIFTY','REF:T|NIFTY')
    output={k:small(records[k]) for k in keys};pairs={}
    for x,y in (('EN163:0008|NIFTY','EN163:0008:PREMIUM|NIFTY'),('EN163:0008|NIFTY','EN163:0008:LONG|NIFTY'),
                ('EN163:0008|NIFTY','REF:N_ONE|NIFTY'),('EN166:0004|SENSEX','EN166:0004:NO_PREMIUM|SENSEX'),
                ('EN166:0004|SENSEX','EN166:0004:RANDOM_STRIKE|SENSEX'),('EN162:0006:SHARED|NIFTY','REF:S|NIFTY')):
        a=records[x];b=records[y];paired=R.pair(a['days']['adverse'],b['days']['adverse'])
        pairs[x+' - '+y]=dict(independent=paired,continuous_difference=round(a['wallet']['adverse']['P']-b['wallet']['adverse']['P'],2),
                            marked_dd_difference=round(a['wallet']['adverse']['liq_dd']-b['wallet']['adverse']['liq_dd'],2))
    assert pairs['EN163:0008|NIFTY - EN163:0008:PREMIUM|NIFTY']['independent']['sum']==158.95
    assert pairs['EN163:0008|NIFTY - REF:N_ONE|NIFTY']['independent']['sum']==5745.36
    assert pairs['EN162:0006:SHARED|NIFTY - REF:S|NIFTY']['independent']['sum']==281.80
    receipts=[t for d in records['EN166:0004|SENSEX']['days']['adverse'] for t in d['parents']]
    assert len(receipts)==6
    support={}
    for key in ('REF:N_ONE|NIFTY','EN163:0008|NIFTY','REF:S|NIFTY','REF:T|NIFTY'):
        ps=[p for d in records[key]['days']['adverse'] for p in d['parents']]
        support[key]=dict(parents=len(ps),positive=sum(p['net']>0 for p in ps),positive_time_exits=sum(p['net']>0 and p['first_exit']=='TIME' for p in ps),target_exits=sum(p['first_exit']=='TARGET' for p in ps))
    assert support['REF:N_ONE|NIFTY']['positive_time_exits']==16
    result=dict(status='PASS',purpose='Prior-result diagnosis only; no EN171-180 scoring',prior_result_commit=commit,committed_inputs_exact=True,
                prior_files=inputs,prior_archive_sha=R.sha(PRIOR/'ledgers14.json.gz'),source_sha=R.source_sha(__file__),records=output,pairs=pairs,existing_exit_support=support,
                sensex_entries=[dict(day=d['day'],strike=t['strike'],direction=t['d'],price=t['entry'],net=t['net']) for d in records['EN166:0004|SENSEX']['days']['adverse'] for t in d['parents']])
    (HERE/'prior-evidence.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('PRIOR EVIDENCE PASS',len(keys),'records,',len(pairs),'paired comparisons; no strategy execution')

if __name__=='__main__':main()
