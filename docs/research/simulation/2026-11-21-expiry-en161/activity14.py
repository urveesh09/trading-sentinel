"""Correct only support-state annotation; frozen policies and cashflows intact."""
from copy import deepcopy
import run14 as R

def active(c,p):
    old=bool(p.get('mechanism14',False) or p.get('mechanisms14'))
    if c.family=='EN163':return old or bool(p.get('armed14'))
    if c.family=='EN168':return old or bool(p.get('model_decided14'))
    if c.family=='EN169':return old or bool(p.get('meta14',{}).get('replacement14'))
    return old

class Records:
    def __init__(self,index,activity):self.raw=R.Records(index);self.index=index;self.activity=activity
    def __iter__(self):return iter(self.raw)
    def __len__(self):return len(self.raw)
    def __contains__(self,k):return k in self.raw
    def __getitem__(self,k):
        raw=self.raw[k]
        if k not in self.activity:return raw
        r=deepcopy(raw);flags=self.activity[k]
        for d in r['days']['adverse']:
            assert len(flags[d['day']])==len(d['parents'])
            for p,f in zip(d['parents'],flags[d['day']]):p['mechanism14']=f
        assert r['wallet']==raw['wallet'] and r['metrics']==raw['metrics'] and R.O.economic_hash(r)==R.O.economic_hash(raw)
        return r

def verify_source():
    R.verify_freeze();f=R.read(R.HERE/'freeze-activity14.json')
    for n,h in f['files'].items():assert R.source_sha(R.HERE/n)==h,n

def main():
    verify_source();raw=R.Records(R.read(R.HERE/'ledger-index14.json'));B,_=R.D.load();R.setup_nulls(B,R.F.registry());activity={};reruns=0
    for c in R.F.registry():
        if c.kind!='CELL' or c.family not in ('EN163','EN168','EN169'):continue
        for u,book in B.items():
            k=c.id+'|'+u
            if k not in raw:continue
            saved=raw[k];flags={}
            for t,d in zip(book,saved['days']['adverse']):
                if c.family=='EN163':
                    full=R.day(t,c,'adverse');assert R.clean(R.trim(t,full))==d,(k,t.day);ps=full['positions'];reruns+=1
                else:ps=d['parents']
                flags[d['day']]=[active(c,p) for p in ps]
            activity[k]=flags
    R.atomic(R.HERE/'activity-map14.json',activity);view=Records(raw.index,activity);checks,nom=R.checks(view,R.F.registry())
    R.atomic(R.HERE/'final-evaluation14.json',dict(view='ACTUAL_MANAGEMENT_STATES',checks=checks,nominated=nom,financial_results_changed=False,pass_thresholds_changed=False,exact_163_day_reruns=reruns))
    print('ACTIVITY VIEW COMPLETE',len(activity),reruns,nom,flush=True)

if __name__=='__main__':main()
