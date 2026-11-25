"""New event state machines. Only completed historical inputs;no outcome labels."""
from dataclasses import replace
import math
import numpy as np
import round34 as R
import economics34 as E


def in_window(t,i):return 780<=t.minute[i]<900
def cache(t):return E.memo(t)


def economical(t,H=2,agree=True,cap=2500,ungated=False):
    key=('EC',H,agree,cap,getattr(t,'scope34',None),ungated)
    if key in cache(t):return cache(t)[key]
    out={};active=False;lastd=None;low=0;lastj=None
    for i in range(22,t.n-1):
        d=E.direction(t,i,futures=agree)
        if d is None:low=0;continue
        if lastd is not None and d!=lastd:active=False;low=0
        lastd=d;p=E.choose(t,i,d,cap)
        if p is None:low=0;continue
        j=p['j'];a=E.edge(t,i,j,H);b=E.edge(t,i-1,j,H)
        if a is None or b is None:low=0;continue
        if lastj!=j:low=0
        lastj=j;low=low+1 if a['ratio']<1 else 0
        if low>=2:active=False
        hit=(not active and a['ratio']>=1.5 and b['ratio']<1.5)
        if ungated:hit=not active
        if hit:
            active=True
            if in_window(t,i):p.update(source34='EC2',edge34=a);out[i]=p
    cache(t)[key]=out;return out


def early(t,x,cap,control):
    out={}
    for i,p in economical(t,cap=cap).items():
        d=p['d'];r=E.er(t,i,10);old=E.adjacent(t,i,10)
        past=t.close[i-5:i]
        if r is None or r<x['setup_ER10'] or old is None or d*old.sum()<=0 or not np.isfinite(past).all():continue
        lo,hi=float(min(past)),float(max(past));width=hi-lo
        if width<=0:continue
        where=(t.close[i]-lo)/width
        if not ((.75<=where<=1) if d==1 else (0<=where<=.25)):continue
        if x['placement']=='EARLY_INSIDE' or control=='IMMEDIATE':out[i]=dict(p,source34='EARLY34');continue
        for k in range(i+1,min(i+3,t.n-1)):
            if not in_window(t,k) or E.direction(t,k)!=d:break
            if (t.close[k]>hi if d==1 else t.close[k]<lo):
                q=E.seal(t,k,d,'CONFIRM34',cap)
                if q:out[k]=dict(q,cue34=i)
                break
    return out


def renewed(t,x,cap,control):
    out={};base=economical(t,cap=cap)
    for i,p in base.items():
        d=p['d'];x0=t.close[i];peak=x0;ep=None
        for k in range(i+1,min(i+16,t.n-1)):
            if not in_window(t,k):break
            if k in base and base[k]['d']!=d:break
            if not np.isfinite([t.close[k],t.f[k,3],t.f[k-1,3]]).all():break
            q=E.choose(t,k,d,cap)
            if q is None:break
            a=E.edge(t,k,q['j']);prev=E.edge(t,k-1,q['j'])
            if a is None or prev is None:break
            if ep is None:
                if d*(t.close[k]-peak)>0:peak=t.close[k]
                excursion=d*(peak-x0)
                if excursion<=0:continue
                pull=d*(peak-t.close[k])/excursion
                if pull>=.2 and a['ratio']<1:ep=dict(at=k,peak=peak,excursion=excursion,inside=None)
                else:continue
            if t.minute[k]-t.minute[ep['at']]>x['pause_minutes']:break
            pull=d*(ep['peak']-t.close[k])/ep['excursion']
            if pull>x['max_retracement']:break
            if .2<=pull<=x['max_retracement']:
                if ep['inside'] is None:ep['inside']=float(t.minute[k])
            proven=ep['inside'] is not None and t.minute[k]-ep['inside']>=1
            recover=d*(t.close[k]-t.close[k-1])>0 and d*(t.f[k,3]-t.f[k-1,3])>0
            recross=a['ratio']>=1.5 and prev['ratio']<1.5
            if proven and recover and (recross or control=='NO_COST'):
                q.update(source34='RENEW34',edge34=a,cue34=i);out[k]=q;break
    return out


def repair(t,x,cap,control):
    out={};ep=None;rearm=-1e9
    for i in range(22,t.n-1):
        now=float(t.minute[i]);sg=E.sigma(t,i);v=t.close[i]
        if ep is None:
            if now<rearm or sg is None or not np.isfinite([v,t.close[i-1]]).all():continue
            r=v-t.close[i-1]
            if abs(r)/sg>=2.5:ep=dict(at=now,old=t.close[i-1],end=v,d=int(np.sign(r)),since=None,last=None)
            continue
        if now-ep['at']>6:ep=None;rearm=now+6;continue
        if not np.isfinite(v):ep['since']=ep['last']=None;continue
        if ep['d']*(v-ep['end'])>0:ep=None;rearm=now+6;continue
        d=-ep['d'];target=ep['end']+x['shock_retracement']*(ep['old']-ep['end'])
        if d*(v-target)>=0:
            if ep['since'] is None or ep['last'] is None or now-ep['last']>1.01:ep['since']=now
            ep['last']=now
        else:ep['since']=None;ep['last']=now
        if ep['since'] is None or now-ep['since']<x['acceptance_minutes']:continue
        if i<1 or not np.isfinite([t.close[i-1],t.f[i,3],t.f[i-1,3]]).all():ep['since']=None;continue
        if d*(v-t.close[i-1])<=0 or d*(t.f[i,3]-t.f[i-1,3])<=0:continue
        trade_d=-d if control=='CONTINUE' else d
        p=E.seal(t,i,trade_d,'REPAIR34',cap,cost=control not in ('NO_COST','CONTINUE'))
        if p and in_window(t,i):out[i]=p
        ep=None;rearm=now+6
    return out


def expansion(t,x,cap,control):
    out={};active=False;below=0;previous=None
    for i in range(22,t.n-1):
        r=E.adjacent(t,i,18)
        if r is None:below=0;previous=None;continue
        a,b=r[-3:],r[:-3];den=float(np.mean(b*b));ss=float(a@a)
        if den<=0 or ss<=0:below=0;previous=None;continue
        ratio=float(np.mean(a*a)/den);con=float(max(a*a)/ss)
        below=below+1 if ratio<1 else 0
        if below>=2:active=False
        cross=previous is not None and previous<x['variance_ratio']<=ratio;previous=ratio
        if active or not cross:continue
        active=True;d=E.direction(t,i);eff=E.er(t,i,3)
        if d is None or eff is None or eff<.60:continue
        if control!='NO_CONCENTRATION' and con>x['max_concentration']:continue
        p=E.seal(t,i,d,'EXPAND34',cap,cost=control!='NO_COST')
        if p and in_window(t,i):out[i]=dict(p,variance_ratio34=ratio,concentration34=con)
    return out


def premium(t,x,cap,control):
    out={};active=False;lastd=None;low=0;lastK=None;W=x['change_window_minutes']
    for i in range(max(22,W+1),t.n-1):
        d=E.direction(t,i)
        if d is None:low=0;continue
        if lastd is not None and d!=lastd:active=False;low=0
        lastd=d
        if not np.isfinite(t.close[i-W]):continue
        available=[K for K in np.unique(t.strikes) if sum(t.strikes==K)>=2]
        if not available:continue
        K=min(available,key=lambda a:(abs(a-t.close[i-W]),a))
        js={int(t.kinds[j]):j for j in np.where(t.strikes==K)[0]}
        if not(1 in js and -1 in js):continue
        def value(k):
            a=t.q[[k-W,k],js[1],3];b=t.q[[k-W,k],js[-1],3]
            if not np.isfinite(np.r_[a,b]).all():return None
            D=((a[1]-a[0])-(b[1]-b[0]))/2;V=((a[1]-a[0])+(b[1]-b[0]))/2
            return d*D>0 and (control in ('NO_COMMON','DIRECTIONAL_ONLY') or d*D>=x['dominance']*max(V,0))
        now,prev=value(i),value(i-1)
        if now is None or prev is None:low=0;continue
        if K!=lastK:low=0
        lastK=K;low=low+1 if not now else 0
        if low>=2:active=False
        if not active and now and not prev:
            active=True;p=E.seal(t,i,d,'PREMIUM34',cap)
            if p and in_window(t,i):out[i]=dict(p,pair_K34=float(K))
    return out


def disagreement(t,x,cap,control):
    out={};active=False;low=0;lastj=None;lastd=None
    for i in range(32,t.n-1):
        d=E.direction(t,i)
        if d is None:low=0;continue
        if lastd is not None and d!=lastd:active=False;low=0
        lastd=d;p=E.choose(t,i,d,cap)
        if p is None:low=0;continue
        j=p['j'];a=[E.edge(t,i,j,W=W,decay='ZERO') for W in (10,30)];b=[E.edge(t,i-1,j,W=W,decay='ZERO') for W in (10,30)]
        if any(v is None for v in a+b):low=0;continue
        if j!=lastj:low=0
        lastj=j;low=low+1 if max(v['ratio'] for v in a)<1 else 0
        if low>=2:active=False
        h=x['cost_hurdle'];cross=any(aa['ratio']>=h and bb['ratio']<h for aa,bb in zip(a,b))
        if active or not cross:continue
        active=True;passers=[v['ratio']>=h for v in a]
        if control=='TEN_ONLY':okay=passers[0]
        elif control=='THIRTY_ONLY':okay=passers[1]
        else:okay=all(passers) or x['disagreement_action']=='ONE_LOT' or control in ('ONE_LOT','FULL')
        if not okay:continue
        if not all(passers) and control!='FULL':p['one_lot34']=True
        if control=='ONE_LOT':p['one_lot34']=True
        p.update(source34='DISAGREE34',edge34=E.edge(t,i,j),models34=[v['pred'] for v in a])
        if in_window(t,i):out[i]=p
    return out


def new_map(m,c,cap):
    f,x,ctl=c.family,c.x,c.control
    if f in (344,345):pm=economical(m,x.get('horizon_minutes',2),x.get('futures_agreement','ON')=='ON',cap,ctl=='UNGATED')
    elif f==346:pm=early(m,x,cap,ctl)
    elif f==347:pm=renewed(m,x,cap,ctl)
    elif f==348:pm=repair(m,x,cap,ctl)
    elif f==349:pm=expansion(m,x,cap,ctl)
    elif f==350:pm=premium(m,x,cap,ctl)
    elif f==351:pm=disagreement(m,x,cap,ctl)
    else:raise KeyError(f)
    out={}
    for i,p in pm.items():
        p=dict(p,meta=dict(p['meta']))
        if ctl=='COMMON_FRESH' and E.direction(m,i,futures=True) is None:continue
        if ctl=='RANDOM_SIDE':
            d=1 if R.V.G.coin('SIDE34',m.und,m.day,i,f)<.5 else -1
            p=E.seal(m,i,d,'RANDOM34',cap,cost=False)
            if p is None:continue
        if ctl=='RANDOM_VETO' and R.V.G.coin('VETO34',m.und,m.day,i)<.5:continue
        if f==345:
            if ctl=='STATIC_LIMIT':p['ceiling34']=dict(limit=p['limit'],static=True)
            else:
                lim=E.limit(m,i,p['j'],x['retain_net_edge'])
                if lim is None:continue
                p['limit']=lim['limit'];p['ceiling34']=lim
            p['validity34']=x['validity_seconds']
        out[i]=p
    return out


def old_map(t,name,s):
    from copy import copy
    from families34 import old_config
    c=old_config(name)
    if c.id in R.Q33.OWN:c=R.Q33.mapped(c)
    # Old source cache keys do not include spread scope;isolate that memo only.
    # Raw precursor feature caches remain immutable-price functions.
    view=copy(t);view.cache32={}
    return R.S32.planmap(view,c,s)


def ec_component(t,cap):
    m=t.minute_tape24 if getattr(t,'native32',False) else t
    return R.DATA.lift(t,economical(m,cap=cap))


def planmap(t,c,s,cap=2500):
    key=('PLAN',c.id,cap,getattr(t,'scope34',None))
    if key in cache(t):return cache(t)[key]
    from families34 import settings,Config
    if c.kind=='REFERENCE':out=old_map(t,c.context,s)
    elif c.family in (344,345,346,347,348,349,350,351):
        m=t.minute_tape24 if getattr(t,'native32',False) else t;out=R.DATA.lift(t,new_map(m,c,cap))
    elif c.family in (352,353,354):out=old_map(t,'MG' if c.context=='MG' else 'B',s)
    elif c.family==355:
        out={i:dict(p,role34='P') for i,p in old_map(t,'B',s).items()}
        if c.control!='NO_RELOAD':
            for i,p in ec_component(t,cap).items():
                if i not in out:out[i]=dict(p,role34='RELOAD',reload34=True,cap34=c.x['reload_cap'])
    elif c.family in (356,357,358):
        out={i:dict(p,role34='P') for i,p in old_map(t,'B',s).items()}
        sources=[]
        if c.control!='IDLE':
            if c.family==357:
                sources=[('EC2',ec_component(t,cap))]
                for cc in [Config('FIXED_EARLY34',346,dict(setup_ER10=.60,placement='EARLY_INSIDE')),Config('FIXED_REPAIR34',348,dict(shock_retracement=.75,acceptance_minutes=2))]:
                    sources.append((cc.id,planmap(t,cc,settings(cc,getattr(t,'native32',False)),cap)))
            else:
                name=c.x['auxiliary'] if c.family==356 else 'MG' if c.x['auxiliary_MG']=='ON' else 'NONE'
                if name=='EC2':sources=[(name,ec_component(t,cap))]
                elif name=='MG':sources=[(name,old_map(t,'MG',settings(Config('FIXED_MG34',352,{},'MG'),True)))]
        for name,pm in sources:
            for i,p in pm.items():
                p=dict(p,role34='A',aux_source34=name)
                if name=='MG':p['gate_mg34']=True
                if i not in out:out[i]=p
                else:out[i]=dict(out[i],candidates34=out[i].get('candidates34',[])+[p])
    else:raise KeyError(c.id)
    cache(t)[key]=out;return out
