"""Expiry-grouped causal ridge action model; insufficient support banks."""
from copy import deepcopy
from collections import defaultdict
import numpy as np
import round14
import run13 as OLD

class Observer:
    def __init__(self):self.rows=[]
    def observe(self,row):self.rows.append(row)
    def choose(self,x):return 'BANK'

class Predictor:
    def __init__(self,rows,day,horizon,ridge,permuted=False):
        prior=[r for r in rows if r['day']<day and str(horizon) in r['delta']]
        self.rows=prior;self.ridge=ridge;self.permuted=permuted;self.calls=0;self.qualified=0;self.continues=0
    def observe(self,row):pass
    def choose(self,x):
        self.calls+=1;rows=self.rows;x=np.asarray(x,dtype=float)
        if len(rows)<100 or len({r['day'] for r in rows})<30 or not np.isfinite(x).all():return 'BANK'
        X=np.array([r['x'] for r in rows],float);y=np.array([r['y'] for r in rows],float)
        if not np.isfinite(X).all() or not np.isfinite(y).all():return 'BANK'
        self.qualified+=1
        mu=X.mean(0);sd=np.maximum(X.std(0),1e-6);Z=np.column_stack((np.ones(len(X)),(X-mu)/sd));z=np.r_[1.,(np.array(x)-mu)/sd]
        groups=defaultdict(list)
        for i,r in enumerate(rows):groups[r['day']].append(i)
        days=sorted(groups);rng=np.random.default_rng(20261121)
        if self.permuted:y=y[rng.permutation(len(y))]
        penalty=np.diag([0.]+[self.ridge]*X.shape[1]);pred=[]
        for _ in range(200):
            picked=rng.choice(days,len(days),replace=True);ix=[i for d in picked for i in groups[d]];a=Z[ix];b=y[ix]
            try:v=float(z@np.linalg.solve(a.T@a+penalty,a.T@b))
            except np.linalg.LinAlgError:return 'BANK'
            if not np.isfinite(v):return 'BANK'
            pred.append(v)
        action='CONTINUE' if np.quantile(pred,.1)>0 else 'BANK';self.continues+=action=='CONTINUE';return action

def predictor(panel,day,horizon,ridge,permuted=False):
    rows=[dict(r,y=r['delta'][str(horizon)]) for r in panel]
    return Predictor(rows,day,horizon,ridge,permuted)

def build(book,scenario):
    import run14 as R,engine14 as E,families14 as F
    c=F.Config('MODEL_PANEL','EN168',dict(ridge=10,continuation_age=24,control='BANK'));out=[]
    for t in book:
        obs=Observer();R.day(t,c,scenario,model=obs)
        for v in obs.rows:
            p=v['parent'];at=v['i'];delta={}
            for h in (24,40,60):
                cc=F.Config('COUNTERFACTUAL','EN168',dict(ridge=10,continuation_age=h,control='CONTINUE'))
                results={}
                for action in ('BANK','CONTINUE'):
                    s=E.initial();s.update(i=at+1,pos=deepcopy(p),intents=2,spent=p['reserve'],risk_budget=2500)
                    s['pos'].update(model_decided14=True,action14=action)
                    if action=='BANK':s['sell']=dict(qty=p['open'],reason='MODEL_BANK14',decided=at,due=at+1)
                    d=E.run_day(t,cc,scenario,state=s);results[action]=d['net']
                delta[str(h)]=round(results['CONTINUE']-results['BANK'],2)
            out.append(dict(day=t.day,x=v['x'],delta=delta,entry_i=p['entry_i'],decision_i=at))
    return out
