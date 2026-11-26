"""Future prices are labels only;calibration sees strictly previous expiry dates."""
from collections import defaultdict,Counter
import math
import numpy as np
import round35 as R
P=R.P
PATH=R.HERE/'_local/labels35.json.gz'
DATA=None


def build():
    assert not PATH.exists();rows=[];dates={};counts=Counter()
    books=[]
    for u,b in P.R.Q32.minute_books().items():
        if u not in ('NIFTY','SENSEX'):continue
        dates[u]=sorted(t.day for t in b);books += [('MINUTE',u,t) for t in b]
    books += [('NATIVE_MINUTE',u,t.minute_tape24) for u,b in P.native_books() for t in b]
    c=P.REG['EN344:0004']
    for lane,u,t in books:
        with P.scope(t,P.F.settings(c),c):
            pm=P.S.new_map(t,c,2500)
            for i,p in pm.items():
                j=p['j'];q=P.EC.prices(t,i,j);assert q is not None
                preds={}
                for W in (10,30):
                    for decay in ('ZERO','MIN_NEGATIVE'):
                        for H in (1,2,4):preds[f'{W}|{decay}|{H}']=P.EC.forecast(t,i,j,W,decay,H)
                label={};sp=P.R.V.L4.spec_of(t)
                for H in (1,2,4):
                    k=i+H
                    if k>=t.n or not np.isfinite(t.q[k,j,3]) or t.q[k,j,3]<=0:
                        label[str(H)]=None;counts['unknown_labels']+=1;continue
                    bid=P.R.V.L4.bid_of(float(t.q[k,j,3]));move=bid-q['bid']
                    net=(bid-q['ask'])*q['lot']-P.R.V.L4.fee(sp,q['ask'],q['lot'],True)-P.R.V.L4.fee(sp,bid,q['lot'],False)
                    dx=None if not np.isfinite([t.close[i],t.close[k]]).all() else p['d']*float(t.close[k]-t.close[i])
                    label[str(H)]=dict(bid=bid,move=move,mark_net=round(net,2),index_directional_move=dx)
                    counts['known_labels']+=1
                rows.append(dict(lane=lane,cohort=u,und=t.und,day=t.day,i=int(i),j=int(j),symbol=t.symbols[j],
                    direction=p['d'],decision_minute=float(t.minute[i]),**q,predictions=preds,labels=label))
        counts['dates']+=1
    R.atomic(PATH,dict(rows=rows,dates=dates,scope='Endpoint labels are not fills;only old MINUTE rows train previous-expiry calibration'))
    R.atomic(R.HERE/'label-input35.json',dict(status='PASS',rows=len(rows),counts=dict(counts),
        file=str(PATH.relative_to(R.HERE)),sha256=R.sha(PATH),performance_summaries_inspected=False))
    print('LABEL INPUT35',len(rows),'cues',dict(counts),'no performance summaries')


def getdata():
    global DATA
    if DATA is None:
        DATA=R.read(PATH);index=defaultdict(list)
        for row in DATA['rows']:
            if row['lane']=='MINUTE':index[row['und'],row['day']].append(row)
        DATA['by_day']=index
    return DATA


def coefficient(data,und,day,x):
    if 'fixed' in x:return dict(value=float(x['fixed']),n=None,training_dates=[],reason='FIXED_CONTROL')
    history=[d for d in data['dates'][und] if d<day][-x['window']:];pp=[];yy=[]
    for d in history:
        for row in data['by_day'].get((und,d),[]):
            p=row['predictions']['10|MIN_NEGATIVE|2'];y=row['labels']['2']
            if p is not None and y is not None and math.isfinite(p):pp.append(p);yy.append(y['move'])
    n=len(pp)
    if n<x['minimum']:return dict(value=None,n=n,training_dates=history,reason='INSUFFICIENT_PRIOR_LABELS')
    p,y=np.array(pp),np.array(yy);ss=float(p@p)
    value=None if ss<=0 else min(1.,max(0.,float(p@y)/(ss+x['prior']*ss/n)))
    return dict(value=value,n=n,training_dates=history,reason='READY' if value is not None else 'ZERO_SCALE')


CACHE={}
def learned(und,day,x):
    key=(und,day,tuple(sorted(x.items())))
    if key not in CACHE:CACHE[key]=coefficient(getdata(),und,day,x)
    return CACHE[key]


if __name__=='__main__':build()
