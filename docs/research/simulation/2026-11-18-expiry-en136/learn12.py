"""Small prior-date-only continuation and daily-controller models."""
from copy import deepcopy
import hashlib,json
import numpy as np
import round12
import engine12 as E,policies12 as P
from families12 import Config,anchor

def literal_day(t,base,sc='adverse'):
    return E.run_day(t,Config('LABEL:'+base,'REF',{},base,'CONTROL'),sc)

def label_data(book):
    daily=[];states=[]
    for k,t in enumerate(book):
        for base in ('S','T'):
            d=literal_day(t,base)
            daily.append(dict(date=k,day=t.day,base=base,net=d['net'],funded=bool(d['trades'])))
            for p in d['positions']:
                cut=p['entry_i']+8
                if cut>=t.n-1 or p.get('exit_i',t.n)<=cut:continue
                snap=E.run_day(t,Config('SNAP','REF',{},base,'CONTROL'),stop_at=cut+1)['state']
                pp=snap['pos']
                if pp is None or pp['entry_i']!=p['entry_i']:continue
                bid=E.bid_at(t,cut,p['j']);x=P.state_features(t,cut,pp,E.L4.spec_of(t),bid)
                if x is None:continue
                now=deepcopy(pp);sp=E.L4.spec_of(t)
                for j in range(cut+1,t.n):
                    f,px=E.execute(sp,t,j,now['j'],'SELL','adverse',now['open'],{})
                    if f:E.L4._sell(sp,now,j,cut,'LABEL_NOW',f,px)
                    if not now['open']:break
                if now['open']:continue
                for h in (1,2,4):
                    s=deepcopy(snap);s['pos']['continue12']=True
                    c=Config('LABEL_CONT','EN141',dict(continuation_minutes=h,margin='ZERO'),base,'CONTROL')
                    later=E.run_day(t,c,'adverse',state=s)
                    same=next((z for z in later['positions'] if z['entry_i']==p['entry_i']),None)
                    if same is None or same.get('unresolved'):continue
                    states.append(dict(date=k,day=t.day,base=base,h=h,x=x.tolist(),y=(same['net']-now['net'])/pp['reserve0']))
    return dict(daily=daily,states=states)

def fit_ridge(rows):
    X=np.array([r['x'] for r in rows]);y=np.array([r['y'] for r in rows]);ds=[r['date'] for r in rows]
    w=np.array([1/ds.count(d) for d in ds]);w/=sum(w)
    mu=w@X;sd=np.sqrt(w@((X-mu)**2));sd[sd<1e-9]=1
    Z=(X-mu)/sd;mean=float(w@y)
    b=np.linalg.solve(Z.T@(w[:,None]*Z)+10*np.eye(3),Z.T@(w*(y-mean)))
    pred=mean+Z@b;mad=float(np.median(abs(y-pred)))
    return dict(mu=mu.tolist(),sd=sd.tolist(),b=b.tolist(),mean=mean,mad=mad,
                rate=float(np.mean(.5*(pred+mean)>0)),dates=len(set(ds)))

def continuation_model(rows,daily,base,h,cut):
    prior=[r for r in rows if r['base']==base and r['h']==h and r['date']<cut]
    funded=len({r['date'] for r in daily if r['base']==base and r['date']<cut and r['funded']})
    if funded<20 or len({r['date'] for r in prior})<10:return None
    return fit_ridge(prior)

def continuation(c,model,t,i,p,sp,bid):
    ctl=c.settings.get('learn_control','')
    if ctl=='HOLD12':return True
    if ctl=='EXIT8' or model is None:return False
    margin=model['mad'] if c.settings['margin']=='PRIOR_RESIDUAL_MAD' else 0.
    if ctl=='UNCONDITIONAL':return model['mean']>margin
    if ctl=='RANDOM':return P.OLD.coin('CONT12',t.day,p['entry_i'],c.settings['continuation_minutes'])<model['rate']
    x=P.state_features(t,i,p,sp,bid)
    if x is None:return False
    pred=model['mean']+(x-np.array(model['mu']))/np.array(model['sd'])@np.array(model['b'])
    return float(.5*(pred+model['mean']))>margin

def controller_model(rows,cut,window,utility):
    lo=max(0,cut-120) if window=='LAST120' else 0
    past=[r for r in rows if lo<=r['date']<cut];sets={b:{r['date'] for r in past if r['base']==b and r['funded']} for b in ('S','T')}
    ready=cut-lo>=60 and all(len(v)>=10 for v in sets.values()) and len(sets['S']|sets['T'])>=20
    info=dict(cut=cut,lo=lo,ready=ready,support={b:len(v) for b,v in sets.items()},scores={})
    if not ready:return info
    def value(r):return (r['net']-(.5*max(0.,-r['net']) if utility=='NET_MINUS_HALF_LOSS_R' else 0))/2500.
    for b in ('S','T'):
        a=np.array([value(r) for r in past if r['base']==b]);old=np.array([value(r) for r in rows if r['base']==b and r['date']<cut])
        mean=.5*(a.mean()+old.mean());rng=np.random.default_rng(144000+cut)
        # Shared date indices per policy preserve paired market-day shocks.
        draws=rng.integers(0,len(a),(500,len(a)))
        boot=.5*(a[draws].mean(1)+old.mean())
        info['scores'][b]=dict(mean=float(mean),sd=float(np.std(boot)),prior=float(old.mean()))
    return info

def controller_action(c,model):
    ctl=c.settings.get('controller_control','')
    if ctl in ('S','T','CASH'):return ctl
    if not model or not model['ready']:return c.settings['fallback']
    ranked=[]
    for b in ('S','T'):
        m=model['scores'][b];score=m['prior'] if ctl=='PRIOR_ONLY' else m['mean']-(m['sd'] if c.settings['uncertainty']=='BOOTSTRAP_SD' else 0)
        ranked.append((score,int(b==c.settings['fallback']),b))
    value,_,b=max(ranked)
    return b if value>0 else 'CASH'

def build_models(book,c,labels):
    out={};cache={};start=60
    if c.family=='EN144':
        # Initial activation is based ONLY on funded-date support, not utility.
        def eligible(k):
            lo=max(0,k-120) if c.settings['window']=='LAST120' else 0
            ss={b:{r['date'] for r in labels['daily'] if r['base']==b and lo<=r['date']<k and r['funded']} for b in ('S','T')}
            return k-lo>=60 and min(map(len,ss.values()))>=10 and len(ss['S']|ss['T'])>=20
        start=next((k for k in range(60,len(book)) if eligible(k)),len(book))
    for k,t in enumerate(book):
        cut=start+(k-start)//20*20 if k>=start else 0
        if cut not in cache:
            if c.family=='EN141':cache[cut]=continuation_model(labels['states'],labels['daily'],c.base,c.settings['continuation_minutes'],cut)
            else:cache[cut]=controller_model(labels['daily'],cut,c.settings['window'],c.settings['utility'])
        out[t.day]=cache[cut]
    return out
