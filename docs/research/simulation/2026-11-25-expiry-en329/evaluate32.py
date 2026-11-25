"""Post-score preregistered screens and descriptive date-level uncertainty.

Never alters signals/settings or registers a candidate. Already exposed history
and unproven exchangeability prohibit formal significance/qualification claims.
"""
from collections import defaultdict
import numpy as np
import run32 as Q


def calibration():
    rng=np.random.default_rng(326200);out={}
    for kind in ('SYMMETRIC','SKEWED'):
        rejects=0
        for trial in range(60):
            common=rng.normal(size=(63,1)) if kind=='SYMMETRIC' else rng.lognormal(0,1.2,size=(63,1))-np.exp(.72)
            noise=rng.normal(size=(63,12))
            a=common*.8+noise*.2
            scale=np.sqrt((a*a).sum(0));observed=np.max(a.sum(0)/scale)
            signs=rng.choice([-1.,1.],size=(999,63));null=np.max((signs@a)/scale,axis=1)
            p=(1+np.count_nonzero(null>=observed))/(len(null)+1);rejects+=p<=.05
        out[kind]=dict(trials=60,false_alarms=rejects,rate=rejects/60)
    return out


def main():
    Q.verify_freeze();assert Q.V.read(Q.HERE/'completed32.json')['status']=='PASS'
    ix=Q.V.read(Q.HERE/'ledger-index32.json');summary=Q.V.read(Q.HERE/'summary32.json')['rows'];rng=np.random.default_rng(326210)
    rows=[];panels=defaultdict(list)
    for r in summary:
        c=Q.REG[r['config']]
        if c.kind!='CELL':continue
        lane,u,ctl=r['lane'],r['index'],r['controller']
        ref='CTL32:333:C10' if c.family in (331,332,333,337) else 'EN338:0001' if c.family==338 and u=='BOTH' else 'REF32:EN319:0007'
        key='|'.join((ref,lane,u,ctl))
        if key not in ix:key='|'.join((ref,lane,u,'PRIMARY'))
        if key not in ix:continue
        a=Q.V.read(Q.CACHE/ix['|'.join((c.id,lane,u,ctl))]['file']);b=Q.V.read(Q.CACHE/ix[key]['file'])
        obj=dict(config=c.id,lane=lane,index=u,controller=ctl,comparator=key,models={},formal_significance=False,qualified=False)
        for sc in ('ordinary','adverse'):
            aa={d['day']:d for d in a['days'][sc]};bb={d['day']:d for d in b['days'][sc]};dates=sorted(set(aa)|set(bb))
            delta=np.array([aa[d]['net']-bb[d]['net'] for d in dates]);n=len(delta)
            changed=int(np.count_nonzero(abs(delta)>.005));samples=rng.integers(0,n,size=(10000,n),dtype=np.int32)
            totals=delta[samples].sum(1);bounds=np.quantile(totals,[.025,.975]).tolist()
            years={}
            for y in sorted({d[:4] for d in dates}):
                ds=[d for d in dates if d.startswith(y)];funded=sum(bool(aa[d]['groups'] or bb[d]['groups']) for d in ds)
                cand=round(sum(aa[d]['net'] for d in ds),2);base=round(sum(bb[d]['net'] for d in ds),2)
                years[y]=dict(funded_union=funded,candidate=cand,control=base,
                    status='INSUFFICIENT_SUPPORT' if funded<10 else 'PASS' if cand>=0 and cand-base>=-max(500,.1*abs(base)) else 'FAIL')
            control_w=b['wallet'][sc];candidate_w=a['wallet'][sc]
            obj['models'][sc]=dict(changed_dates=changed,delta_fresh=round(float(delta.sum()),2),bootstrap_delta_interval=bounds,
                higher_continuous=candidate_w['P']>control_w['P'],dd_within_screen=candidate_w['liq_dd']<=max(1.25*control_w['liq_dd'],500),
                net_without_best2=r['independent'][sc]['without_top2'],years=years)
            panels[lane,u,ctl,sc].append((c.id,delta))
        sufficient=all(z['changed_dates']>=10 for z in obj['models'].values())
        numerical=all(z['higher_continuous'] and z['dd_within_screen'] and z['net_without_best2']>0 and all(y['status']=='PASS' for y in z['years'].values()) for z in obj['models'].values())
        obj['development_screen']='NUMERICAL_LEAD_EXPOSED_ONLY' if sufficient and numerical else 'INSUFFICIENT_SUPPORT' if not sufficient else 'FAIL_SCREEN'
        rows.append(obj)
    randomization={}
    for key,vals in panels.items():
        A=np.stack([v for _,v in vals],axis=1);n=len(A);scale=np.sqrt((A*A).sum(0));scale[scale==0]=1
        obs=A.sum(0)/scale
        if n<=10:signs=np.array([[1. if i&(1<<k) else -1. for k in range(n)] for i in range(2**n)])
        else:signs=rng.choice([-1.,1.],size=(10000,n))
        null=(signs@A)/scale;maximum=null.max(1)
        randomization['|'.join(key)]=[dict(config=c,raw_p=float((1+sum(null[:,j]>=obs[j]))/(len(null)+1)),max_stat_p=float((1+sum(maximum>=obs[j]))/(len(null)+1))) for j,(c,_) in enumerate(vals)]
    Q.V.atomic(Q.HERE/'screen32.json',dict(status='COMPLETE_DESCRIPTIVE_ONLY',rows=rows,sign_randomization=randomization,
        null_sanity=calibration(),formal_significance=False,
        limits='Whole-date resampling only. All history exposed;prior-round adaptive selection and stateful/nonexchangeable outcomes remain. Null sanity on synthetic distributions does not certify market inference. Native NIFTY has two complete-request sessions;others partial. No qualification or registration.'))
    print('SCREEN32',len(rows),'comparisons;all already exposed,formal significance disabled')


if __name__=='__main__':main()
