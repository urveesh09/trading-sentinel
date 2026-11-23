"""Post-score presentation of the registered activity correction; no tuning."""
import sys
from collections import Counter
import run14 as R
import activity14 as A

def view():return A.Records(R.read(R.HERE/'ledger-index14.json'),R.read(R.HERE/'activity-map14.json'))

def report():
    ev=R.read(R.HERE/'final-evaluation14.json');rs=view();read=R.read;records=R.Records
    def corrected(path):
        value=read(path)
        if str(path).endswith('results14.json'):value=dict(value,checks=ev['checks'],nominated=ev['nominated'])
        return value
    R.read=corrected;R.Records=lambda index:rs
    try:__import__('report14').main()
    finally:R.read=read;R.Records=records
    for name in ('ANATOMY14.md','ANATOMY14-tables.md','COMPONENTS14.md'):
        p=R.HERE/name;s=p.read_text(encoding='utf-8');s=s.replace('\n\n','\n\nFinal actual-management-state view; frozen financial results unchanged. See ACTIVITY14.md.\n\n',1);p.write_text(s,encoding='utf-8')

def summary_record(r):
    import report14
    return dict(independent=r['metrics'],wallet={sc:{k:v for k,v in a.items() if k!='days'} for sc,a in r['wallet'].items()},tails={sc:report14.tail(ds) for sc,ds in r['days'].items()},model_stats=r['model_stats'])

def insights():
    rs=view();ev=R.read(R.HERE/'final-evaluation14.json');by={c.id:c for c in R.F.registry()};refs={k:summary_record(rs[k]) for k in rs if k.startswith('REF:')};families={}
    for f in range(161,171):
        cs=[c for c in by.values() if c.kind=='CELL' and c.family=='EN'+str(f)]
        best=max(cs,key=lambda c:rs[c.id+'|NIFTY']['wallet']['adverse']['P']);best_pair=max(cs,key=lambda c:ev['checks'][c.id]['paired']['sum'])
        families[str(f)]=dict(best_wallet=best.id,best_wallet_record=summary_record(rs[best.id+'|NIFTY']),best_wallet_checks=ev['checks'][best.id],best_paired=best_pair.id,best_paired_checks=ev['checks'][best_pair.id],statuses=dict(Counter(ev['checks'][c.id]['status'] for c in cs)))
    nominations={cid:summary_record(rs[cid+'|NIFTY']) for cid in ev['nominated']}
    R.atomic(R.HERE/'insights14.json',dict(references=refs,families=families,nominations=nominations,all_statuses=dict(Counter(v['status'] for v in ev['checks'].values())),scope='development data, no fresh or live qualification'))
    print('INSIGHTS SAVED')

def controls():
    rs=view();reg=R.F.registry();out={};lines=['# Matched control differences — all candidates','','NIFTY adverse; positive difference favours candidate. These are development comparisons, not new selections.','',
    '|Cell|Control|Independent paired net|Continuous P difference|Marked DD difference|Changed parents|','|---|---|---:|---:|---:|---:|']
    for c in reg:
        if c.kind!='CELL':continue
        a=rs[c.id+'|NIFTY'];rows={}
        for ctl in reg:
            if ctl.kind!='CONTROL' or not ctl.id.startswith(c.id+':'):continue
            b=rs[ctl.id+'|NIFTY'];p=R.pair(a['days']['adverse'],b['days']['adverse']);w=round(a['wallet']['adverse']['P']-b['wallet']['adverse']['P'],2);dd=round(a['wallet']['adverse']['liq_dd']-b['wallet']['adverse']['liq_dd'],2)
            rows[ctl.id]=dict(paired=p,continuous_difference=w,marked_dd_difference=dd)
            lines.append(f"|{c.id}|{ctl.id}|{p['sum']:.2f}|{w:.2f}|{dd:.2f}|{p['changed_parents']}|")
        out[c.id]=rows
    R.atomic(R.HERE/'matched-controls14.json',out);(R.HERE/'MATCHED_CONTROLS14.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print('MATCHED CONTROLS SAVED')

if __name__=='__main__':{'report':report,'insights':insights,'controls':controls}[sys.argv[1]]()
