"""Causal opportunity layer. Minute analogues never pretend to be second observations."""
from copy import deepcopy
import math
import numpy as np
import round27 as V
G=V.G;C=V.C;P=V.P23;S24=V.R24.S;L4=V.L4

def minute(t):return t.minute_tape24 if C.native(t) else t
def idx(t,i):
    if not C.native(t):return i
    return int(np.searchsorted(t.minute_tape24.minute*60+1,t.seconds24[i],side='right')-1)
def direction(m,i):
    if i<10:return None
    a=m.close[i]-m.close[i-10];b=m.f[i,3]-m.f[i-10,3]
    return int(np.sign(a)) if np.isfinite([a,b]).all() and a*b>0 else None
def lift(t,plans):
    if not C.native(t):return plans
    out={};m=minute(t)
    for i,p in plans.items():
        k=int(m.minute[i]*60-1-33300)
        if 0<=k<t.n:out[k]=dict(p,i=k,minute_reference24=int(i))
    return out
def base(t,s):return S24.mapped_reference(t,s)
def make(m,i,d,label):return P.plan(m,i,d,label,'LEASE')
def sig(t,c,s):
    key=('PLAN27',c.id)
    cache=t.__dict__.setdefault('cache27',{})
    if key in cache:return cache[key]
    f,x,ctl=c.family,c.x,c.control
    if f==282:
        out=inside(t,x,ctl);cache[key]=out;return out
    m=minute(t);pm=P.planmap(m,s)
    if f==281:
        state=G.router_states(m,x['gate'],.10)
        ev={i:d for i,d in G.cusum(m,x['h'],.25).items() if state.get(i)=='TREND'}
        pm=P.build(m,ev,'EN281','LEASE')
    elif f==283:pm=pullback(m,x)
    elif f==284:pm=renewed(m,x,ctl,s)
    elif f==287:pm={i:p for i,p in pm.items() if pays(m,i,p,x,ctl)}
    elif f==288:pm=expansion(m,x,ctl)
    elif f==289:pm=maturity(m,pm,x,ctl)
    out=lift(t,pm);cache[key]=out;return out

def pullback(m,x):
    state=G.router_states(m,.60,.10);sx,_=G.sig(m);out={};ep=None;prev=None
    for i in range(m.n):
        st=state.get(i);d=direction(m,i)
        if st!='TREND' or d is None:ep=None;prev=st;continue
        if ep is None and prev!='TREND' and np.isfinite(sx[i]):ep=dict(d=d,x0=m.close[i],s=sx[i],ext=d*m.close[i],at=m.minute[i],armed=False,used=False)
        prev=st
        if not ep:continue
        if ep['d']!=d or d*(m.close[i]-ep['x0']) < -ep['s'] or m.minute[i]-ep['at']>5:ep['used']=True
        if ep['used']:continue
        v=d*m.close[i];ep['ext']=max(ep['ext'],v)
        if not ep['armed'] and ep['ext']-v>=x['pullback_sigma']*ep['s']:ep.update(armed=True,trough=v,armed_i=i);continue
        if ep['armed']:
            ep['trough']=min(ep['trough'],v)
            if i>ep['armed_i'] and v-ep['trough']>=x['recovery_sigma']*ep['s']:
                p=make(m,i,d,'EN283')
                if p:out[i]=p
                ep['used']=True
    return out

def renewed(m,x,ctl,s):
    """Arm on a prospective capped-next-open refusal, then causal reset+new joint CUSUM.
    Refusal at i+1 is not known at i. This plan map never backdates the reset or new event.
    Execution-dependent refusals beyond the declared open-ask proxy are deliberately excluded.
    """
    master=P.planmap(m,s);sx,sf=G.sig(m);state=G.router_states(m,.60,.10)
    out=dict(master);ep=None
    for i in range(1,m.n-1):
        if i-1 in master:
            p=master[i-1];q=G.pick(m,i-1,p,'ORIGINAL',2500,30000)
            if q:
                j=q['j'];o=m.q[i,j,0];ref=L4.ask_of(float(m.q[i-1,j,3]))
                if np.isfinite(o) and L4.ask_of(float(o))>L4.E.down(ref*1.01) and np.isfinite(sx[i]):
                    ep=dict(d=p['d'],at=float(m.minute[i]),s=float(sx[i]),ext=p['d']*m.close[i],reset=False,gx=0.,gf=0.)
        if ep is None:continue
        if m.minute[i]-ep['at']>x['timeout_minutes'] or state.get(i)!='TREND':ep=None;continue
        d=ep['d'];v=d*m.close[i];ep['ext']=max(ep['ext'],v)
        if not ep['reset']:
            if ep['ext']-v>=x['reset_sigma']*ep['s'] or ctl=='NO_RESET':ep['reset']=True;ep['reset_i']=i
            continue
        if not np.isfinite([sx[i],sf[i],m.close[i-1],m.f[i-1,3],m.close[i],m.f[i,3]]).all():ep=None;continue
        ep['gx']=max(0.,ep['gx']+d*(m.close[i]-m.close[i-1])/sx[i]-.25)
        ep['gf']=max(0.,ep['gf']+d*(m.f[i,3]-m.f[i-1,3])/sf[i]-.25)
        if min(ep['gx'],ep['gf'])>=3 and direction(m,i)==d:
            p=make(m,i,d,'EN284')
            if p:out[i]=p
            ep=None
    return out

def pays(m,i,p,x,ctl):
    if i<11:return False
    q=G.pick(m,i,p,'ORIGINAL',2500,30000)
    if not q:return False
    j=q['j'];px=m.q[i-10:i+1,j,3];xx=m.close[i-10:i+1]
    dp=np.diff(px);dx=np.diff(xx);ok=np.isfinite(dp)&np.isfinite(dx)
    if ok.sum()<8 or np.dot(dx[ok],dx[ok])<=0:return False
    beta=float(np.dot(dx[ok],dp[ok])/np.dot(dx[ok],dx[ok]))
    if p['d']*beta<=0:return False
    residual=0 if ctl=='NO_RESIDUAL' else min(0,float(np.median(dp[ok]-beta*dx[ok])))
    gross=x['horizon_minutes']*max(0,beta*(m.close[i]-m.close[i-3])/3+residual)
    ask,bid,lim,cost=G.quote(m,i,j,p['r'])
    return cost/ask<=.05 if ctl=='COST_ONLY' else gross>=x['cost_hurdle']*cost

def expansion(m,x,ctl):
    sx,_=G.sig(m);out={};ep=None;blocked=-1
    for i in range(65,m.n-1):
        if not G.window(m,i):continue
        if ep:
            if m.minute[i]-ep['at']>5:ep=None
            else:
                d=1 if m.close[i]>=ep['hi']+x['breakout_sigma']*ep['s'] else -1 if m.close[i]<=ep['lo']-x['breakout_sigma']*ep['s'] else 0
                if d and np.isfinite([m.close[i-3],m.f[i,3],m.f[i-3,3]]).all() and d*(m.close[i]-m.close[i-3])>0 and d*(m.f[i,3]-m.f[i-3,3])>0:
                    if ctl=='RANDOM_SIDE':d=1 if G.coin('EXP27',m.day,i)<.5 else -1
                    p=make(m,i,d,'EN288')
                    if p:out[i]=p
                    ep=None;blocked=i+5
            continue
        e=G.er(m,i,10)
        if i<blocked or e is None or e>.30 or not np.isfinite(sx[i]):continue
        windows=[m.close[k-4:k+1] for k in range(i-64,i-4)]
        if len(windows)!=60 or any(not np.isfinite(v).all() for v in windows):continue
        current=m.close[i-4:i+1]
        if np.ptp(current)<=np.quantile([np.ptp(v) for v in windows],x['compression_quantile']):
            ep=dict(hi=float(np.max(current)),lo=float(np.min(current)),s=float(sx[i]),at=float(m.minute[i]))
    return out

def maturity(m,pm,x,ctl):
    states=G.router_states(m,.60,.10);sx,_=G.sig(m);out={};ep=None;prev=None
    for i in range(m.n):
        st=states.get(i);d=direction(m,i)
        if st!='TREND' or d is None:ep=None
        elif ep is None and prev!='TREND' and np.isfinite(sx[i]):ep=dict(d=d,x0=m.close[i],s=sx[i],off=False)
        prev=st
        if i not in pm:continue
        veto=ep is not None and (ep['off'] or ep['d']*(m.close[i]-ep['x0'])>x['maturity_sigma']*ep['s'])
        if ctl=='RANDOM_VETO':veto=G.coin('MAT27',m.day,i)<.25 # fixed ex-ante activity control, not money fitted
        if veto and ep and x['response']=='WAIT_NEW_EPISODE':ep['off']=True
        if not veto:out[i]=pm[i]
    return out

def inside(t,x,ctl):
    if not C.native(t):return {}
    m=minute(t);state=G.router_states(m,.60,.10);sx,_=G.sig(m);out={};ep=None;last_min=None;cool=-1e9;pending=None
    for i in range(t.n-1):
        now=C.seconds(t,i);k=idx(t,i)
        if k<21 or not 780<=t.minute[i]<900:continue
        if pending is not None and now>=pending['when']:
            if state.get(k)=='TREND' and direction(m,k)==pending['d']:
                p=S24.make(t,i,pending['d'],'EN282','LEASE',clock27='NATIVE_WAIT')
                if p:out[i]=p
            pending=None
        minute_key=int(now//60)
        if minute_key!=last_min:
            last_min=minute_key;d=direction(m,k);ep=None
            if state.get(k)=='TREND' and d is not None and np.isfinite([sx[k],t.close[i]]).all():ep=dict(d=d,x=t.close[i],s=sx[k],since=None,done=False)
        if not ep or ep['done'] or now<cool:continue
        if not np.isfinite(t.close[i]) or t.xage24[i]>5:ep['since']=None;continue
        if t.xage24[i]>1:continue # held as-of copies cannot confirm persistence
        hit=ep['d']*(t.close[i]-ep['x'])>=x['sigma_displacement']*ep['s']
        if not hit:ep['since']=None;continue
        if ep['since'] is None:ep['since']=now
        if now-ep['since']<x['persistence_seconds']:continue
        if ctl=='MINUTE_WAIT':
            pending=dict(when=(minute_key+1)*60+1,d=ep['d'])
        else:
            p=S24.make(t,i,ep['d'],'EN282','LEASE',clock27='NATIVE')
            if p:out[i]=p
        ep['done']=True;cool=now+300
    return out
