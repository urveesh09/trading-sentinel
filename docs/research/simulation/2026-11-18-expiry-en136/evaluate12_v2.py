"""Fix a source-proven controller mechanism counter; no strategy execution."""
from collections import Counter
import recover12 as Q

def signatures(day):
    return Counter(Q.R.parent_signature(p) for p in day['parents'])

def supported_changes(days,base,models):
    prior={d['day']:d for d in base}
    return sum(bool(models.get(d['day'],{}).get('ready',False)) and signatures(d)!=signatures(prior[d['day']]) for d in days)

def main():
    Q.verify_source();manifest=Q.read(Q.HERE/'evaluation-counter-freeze12.json')
    for name,sha in manifest['files'].items():assert Q.R.source_sha(Q.HERE/name)==sha
    ev=Q.read(Q.HERE/'evaluation12.json');raw=Q.Records(Q.read(Q.HERE/'ledger-index12.json'));combined=Q.Records(dict(raw.index,**ev['corrected_index']))
    for c in Q.F.registry():
        if c.kind!='CELL' or c.family!='EN144' or c.id not in ev['checks']:continue
        row=ev['checks'][c.id];r=combined[c.id+'|NIFTY'];base=raw[c.deployable+'|NIFTY']
        count=supported_changes(r['days']['adverse'],base['days']['adverse'],r['model_support'])
        row['supported_changed_decisions']=count
        row['checks']['support']=row['own']['changed_parents']>=20 and count>=5
        row['passed']=all(row['checks'].values())
    passing=sorted([(min(v['own']['without_top2'],v['vs_S']['without_top2']),combined[k+'|NIFTY']['wallet']['adverse']['liq_dd'],k,combined[k+'|NIFTY']['hash']) for k,v in ev['checks'].items() if v['passed']],key=lambda a:(-a[0],a[1],a[2]))
    seen=set();chosen=[]
    for _,_,cid,h in passing:
        if h not in seen:seen.add(h);chosen.append(cid)
        if len(chosen)==2:break
    ev['view']='POST_SUPPORTED_FIT_AND_CONTROLLER_MECHANISM_COUNTER_V2';ev['nominated']=chosen
    Q.atomic(Q.HERE/'evaluation12-v2.json',ev)
    Q.R.emit('counter_evaluation_complete',nominated=chosen)

if __name__=='__main__':main()
