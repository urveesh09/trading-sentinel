"""Prior-only, small action controller integrated with the actual engine book."""
from dataclasses import replace
import hashlib,json,math
import numpy as np
import round11  # noqa: F401
import learn10 as OLD
import lab9
from families11 import Config,config_rule
from engine11 import run_day
from data8 import L7
L4=L7.L4

PROFILES={
 'B0':Config('ACTION:B0','REF',{},'B0','CONTROL'),
 'NEAR_B0':Config('ACTION:NEAR_B0','EN126',dict(contract='NEAREST_SAME_ROOM',target=1.,hold=12,override=dict(max_lots=1)),'B0','CONTROL'),
 'NEAR_B2':Config('ACTION:NEAR_B2','EN126',dict(contract='NEAREST_SAME_ROOM',target=1.,hold=12),'B2','CONTROL'),
}
ORDER=list(PROFILES)


def features(t,i,d):
    sp=L4.spec_of(t); r=replace(config_rule(PROFILES['NEAR_B0']),admit9=False)
    pk=lab9.contract_pick(sp,t,i,d,r,2500.,30000.)
    if pk is None: return None
    return np.array([(t.minute[i]-780)/90.,lab9.friction(sp,t,i,pk[0],pk[2])],float)


def events(t):
    out=[]
    for i in np.flatnonzero((t.sig11['B0']!=0)|(t.sig11['B2']!=0)):
        i=int(i); d=int(t.sig11['B0'][i] or t.sig11['B2'][i]); x=features(t,i,d)
        if x is None or not np.isfinite(x).all(): continue
        av=[a for a,c in PROFILES.items() if t.sig11[c.base][i]==d]
        out.append(dict(i=i,d=d,x=x.tolist(),actions=av))
    return out


def labels(book):
    out=[]
    for k,t in enumerate(book):
        for e in events(t):
            for a in e['actions']:
                arr=np.zeros(t.n,np.int8); arr[e['i']]=e['d']
                day=run_day(t,PROFILES[a],'adverse',direct=arr,details=False)
                out.append(dict(date=k,day=t.day,i=e['i'],action=a,x=e['x'],
                    y=(day['net']-.5*max(0.,-day['net']))/2500.,funded=day['trades']>0))
    return out


def fit_one(rows):
    X=np.array([r['x'] for r in rows]); y=np.array([r['y'] for r in rows]); dates=np.array([r['date'] for r in rows])
    w=OLD.weights(dates)
    mean=float(np.dot(w,y)/w.sum()); base=float(np.dot(w,(y-mean)**2)); best=None
    funded=np.array([r['funded'] for r in rows],bool)
    for f in range(X.shape[1]):
        for threshold in np.unique(np.quantile(X[:,f],np.arange(.1,.91,.1))):
            left=X[:,f]<=threshold
            if len(set(dates[left&funded]))<20 or len(set(dates[(~left)&funded]))<20: continue
            a=float(np.dot(w[left],y[left])/w[left].sum()); b=float(np.dot(w[~left],y[~left])/w[~left].sum())
            err=float(np.dot(w[left],(y[left]-a)**2)+np.dot(w[~left],(y[~left]-b)**2))
            if err<base-1e-12 and (best is None or err<best[0]-1e-12): best=err,f,float(threshold),a,b
    return (('STUMP',*best[1:]) if best else ('CONST',mean)),mean


class Model:
    def __init__(self,rows,cut,history):
        self.cut=cut; self.history=history; self.actions={}
        lo=0 if history=='ALL_PRIOR' else max(0,cut-int(history))
        past=[r for r in rows if lo<=r['date']<cut]
        assert all(r['date']<cut for r in past)
        for a in ORDER:
            sub=[r for r in past if r['action']==a]
            if len({r['date'] for r in sub if r['funded']})<20: continue
            stump,mean=fit_one(sub); dates=sorted({r['date'] for r in sub}); by={d:[r for r in sub if r['date']==d] for d in dates}
            rng=np.random.default_rng(135000+cut+ORDER.index(a)); boots=[]
            for b in range(200):
                sample=rng.choice(dates,len(dates),replace=True); rs=[]
                for n,d in enumerate(sample):
                    rs.extend(dict(r,date=n) for r in by[d])
                boots.append(fit_one(rs))
            self.actions[a]=dict(stump=stump,mean=mean,boots=boots,dates=len(dates),funded_dates=len({r['date'] for r in sub if r['funded']}))
        self.identity=hashlib.sha256(json.dumps(dict(cut=cut,history=history,
            train=[(r['date'],r['i'],r['action'],r['y'],r['x']) for r in past]),sort_keys=True).encode()).hexdigest()[:20]

    def score(self,action,x,shrink,penalty,unconditional=False):
        a=self.actions[action]; X=x.reshape(1,-1)
        if unconditional: shrink=1.
        pred=(1-shrink)*float(OLD.predict(a['stump'],X)[0])+shrink*a['mean']
        draws=[(1-shrink)*float(OLD.predict(st,X)[0])+shrink*mu for st,mu in a['boots']]
        return pred-penalty*float(np.std(draws))

    def describe(self):
        return dict(id=self.identity,cut=self.cut,history=self.history,
            actions={a:{k:v for k,v in p.items() if k!='boots'} for a,p in self.actions.items()})


def models_for(book,rows,history):
    out={}; cache={}
    for k in range(100,len(book)):
        cut=100+(k-100)//20*20
        if cut not in cache: cache[cut]=Model(rows,cut,history)
        out[book[k].day]=cache[cut]
    return out


def choose(t,i,cfg,s,model):
    x=cfg.settings; ctl=x.get('controller_control','')
    av=[a for a,c in PROFILES.items() if t.sig11[c.base][i]]
    if not av: return None
    d=int(t.sig11[PROFILES[av[0]].base][i]); feat=features(t,i,d)
    if feat is None: return None
    if ctl in ORDER:
        action=ctl if ctl in av else None
    elif ctl=='PRIORITY':
        action='NEAR_B0' if 'NEAR_B0' in av else 'NEAR_B2' if 'NEAR_B2' in av else None
    else:
        supported=[a for a in av if model is not None and a in model.actions]
        if not supported:
            action='B0' if 'B0' in av else None
            s['notes'].append(('CONTROLLER_FALLBACK',i))
        else:
            ranked=[(model.score(a,feat,x['shrinkage'],x['instability_penalty'],ctl=='UNCONDITIONAL'),-ORDER.index(a),a) for a in supported]
            val,_,action=max(ranked)
            if val<=0:
                s['notes'].append(('CONTROLLER_CASH',i)); return None
    if action is None: return None
    if model is not None: s['controller']['model_id']=model.identity
    return d,config_rule(PROFILES[action]),dict(action11=action),'ACTION:'+action
