"""Finite causal event/economic mechanisms. Never reads a future outcome or score."""
from copy import deepcopy
from dataclasses import replace
import math
import numpy as np
import round32 as V
import data32 as DATA


def cache(t):return t.__dict__.setdefault('cache32',{})
def native(t):return bool(getattr(t,'native32',False))
def at(t,i,seconds):
    if native(t):return i-int(seconds) if i>=seconds else None
    k=int(np.searchsorted(t.minute,float(t.minute[i])-seconds/60))
    return k if k<=i and abs(t.minute[k]-(t.minute[i]-seconds/60))<1e-7 else None


def sample(t,i,span,end_before=0):
    if i-span-end_before<0:return None
    ks=np.arange(i-span-end_before,i-end_before+1,5,dtype=int)
    a=t.close[ks];good=np.isfinite(a)
    if good.mean()<.90 or np.any(~good[:-1]&~good[1:]) or not(good[0] and good[-1]):return None
    return ks,a


def stats(t,i,W):
    z=sample(t,i,W)
    if z is None:return None
    ks,a=z;r=np.diff(a);r=r[np.isfinite(r)]
    den=np.abs(r).sum()
    if den<=0:return None
    return float(a[-1]-a[0]),float(abs(a[-1]-a[0])/den)


def sigma(t,i):
    z=sample(t,i,180,5)
    if z is None:return None
    r=np.diff(z[1]);r=r[np.isfinite(r)];v=float(np.sqrt(np.mean(r*r)))
    return v if v>0 else None


def plan(t,i,d,label,stream='P',start=780,end=900):
    m,k=DATA.view(t,i)
    if m is None or not np.isfinite(t.close[i]):return None
    z=V.P.LATE[t.und];r=replace(z['rule'],start=start,end=end,slots=1)
    atr=float(m.features[r.look][k,4])
    if not np.isfinite(atr) or atr<=0:return None
    return dict(i=int(i),d=int(d),r=r,meta=dict(z['meta'],entry22=label),tag=z['tag'],atr=atr,
                parent='LEASE',mult=1.,raw22=True,stream32=stream)


def micro_events(t,W,h,control=''):
    out={};state=side=reads=below=0
    for i in range(t.n-1):
        sec=int(t.seconds24[i])
        if sec%5 or not 780<=t.minute[i]<900:continue
        z=stats(t,i,W);sg=sigma(t,i);k=at(t,i,30)
        if z is None or sg is None or k is None:side=reads=below=0;continue
        change,er=z;d=int(np.sign(change))
        if state:
            below=below+1 if er<.45 else 0
            if below>=2 or d!=state:state=reads=side=below=0
        if state:continue
        f=t.f[i,3]-t.f[k,3]
        good=d and d*change/(sg*math.sqrt(W/5))>=h and er>=.60 and (control=='X_ONLY' or np.isfinite(f) and d*f>0)
        reads=reads+1 if good and d==side else 1 if good else 0;side=d if good else 0
        if reads>=2:
            out[i]=d;state=d;reads=side=below=0
    return out


def reversal_events(t,excursion,acceptance):
    out={};ep=None;rearm=0
    for i in range(t.n-1):
        now=int(t.seconds24[i]);x=t.close[i]
        if now%5 or not 780<=t.minute[i]<900:continue
        if not np.isfinite(x):
            if ep:ep['inside']=None
            continue
        if ep is None:
            if now<rearm:continue
            past=sample(t,i-5,300);sg=sigma(t,i)
            if past is None or sg is None:continue
            hi=float(np.nanmax(past[1]));lo=float(np.nanmin(past[1]));noise=sg*math.sqrt(12)
            d=1 if x>=hi+excursion*noise else -1 if x<=lo-excursion*noise else 0
            if d:ep=dict(s=d,hi=hi,lo=lo,at=now,inside=None,reads=0)
            continue
        if now-ep['at']>30 or (ep['inside'] is not None and not ep['lo']<=x<=ep['hi']):ep=None;rearm=now+300;continue
        if ep['lo']<=x<=ep['hi']:
            k=at(t,i,10);f=at(t,i,30);d=-ep['s']
            good=k is not None and f is not None and np.isfinite([t.close[k],t.f[i,3],t.f[f,3]]).all() and d*(x-t.close[k])>0 and d*(t.f[i,3]-t.f[f,3])>0
            if not good:ep['inside']=None;ep['reads']=0;continue
            if ep['inside'] is None:ep['inside']=now
            ep['reads']+=1
            if now-ep['inside']>=acceptance and ep['reads']>=2:out[i]=d;ep=None;rearm=now+300
    return out


def morning_events(m):
    """Exact h3/.25 CUSUM arithmetic, full-session warmup, no entry-window resets."""
    sx,sf=V.G.sig(m);g=[0.,0.,0.,0.];block=-1e9;out={};imp={}
    for i in range(1,m.n-1):
        if m.minute[i]<576:continue
        if not np.isfinite([m.close[i],m.close[i-1],m.f[i,3],m.f[i-1,3],sx[i],sf[i]]).all():g=[0.,0.,0.,0.];continue
        a=(m.close[i]-m.close[i-1])/sx[i];b=(m.f[i,3]-m.f[i-1,3])/sf[i]
        g=[max(0,g[0]+a-.25),max(0,g[1]-a-.25),max(0,g[2]+b-.25),max(0,g[3]-b-.25)]
        if m.minute[i]<block:continue
        up=min(g[0],g[2])>=3;dn=min(g[1],g[3])>=3
        if up!=dn:
            imp[i]=1 if up else -1
            g=[0.,0.,0.,0.];block=m.minute[i]+5
    state='UNCERTAIN';last=-1e9;previous=None
    for i in range(21,m.n-1):
        er=V.G.er(m,i,10);a=m.close[i]-m.close[i-10];b=m.f[i,3]-m.f[i-10,3]
        if er is None or not np.isfinite([a,b]).all():previous=None;continue
        same=np.sign(a)==np.sign(b)!=0
        raw='TREND' if er>.70 and same else 'ROTATION' if er<.50 and i not in imp else 'UNCERTAIN'
        if raw!=state and raw==previous and m.minute[i]-last>=3:state=raw;last=m.minute[i]
        previous=raw
        if i in imp and state=='TREND':out[i]=imp[i]
    return out


def response(t,i,j,model='LINEAR30',horizon=2):
    m=t.minute_tape24 if native(t) else t;k=DATA.minute_index(t,i) if native(t) else i
    if k<31:return None
    px=m.q[k-31:k,j,3];xx=m.close[k-31:k];dy=np.diff(px);dx=np.diff(xx)
    good=np.isfinite(dx)&np.isfinite(dy)
    if good.sum()<24 or not np.isfinite([t.close[i],m.close[k-3]]).all():return None
    dx=dx[good];dy=dy[good];sd=float(np.std(dx,ddof=1))
    if sd<=1e-10 or float(dx@dx)<=0:return None
    velocity=float(np.clip((t.close[i]-m.close[k-3])/3,-3*sd,3*sd))
    if model=='LINEAR30':return horizon*float(dx@dy/(dx@dx))*velocity
    X=np.column_stack((dx,dx*dx));means=X.mean(0);scales=X.std(0,ddof=1)
    if np.any(scales<=1e-10):return None
    Z=(X-means)/scales
    if np.linalg.matrix_rank(np.column_stack((np.ones(len(Z)),Z)))<3:return None
    lam=1. if model=='QUADRATIC_RIDGE1' else 10.
    beta=np.linalg.solve(Z.T@Z+lam*np.eye(2),Z.T@(dy-dy.mean()))
    future=np.array([velocity,velocity**2+sd**2]);pred=dy.mean()+float(((future-means)/scales)@beta)
    return horizon*pred


def pays(t,i,j,model,h):
    z=response(t,i,j,model);sp=V.L4.spec_of(t);raw=t.q[i,j,3]
    if z is None or not np.isfinite(raw) or raw<=0:return False
    ask=V.L4.ask_of(float(raw));bid=V.L4.bid_of(float(raw));q=sp.lot
    cost=(ask-bid)*q+V.L4.fee(sp,ask,q,True)+V.L4.fee(sp,bid,q,False)
    return z*q>=h*cost


def base(t,s,ungated=False):
    m=t.minute_tape24 if native(t) else t;ss=deepcopy(s)
    if ungated:ss.get('r29',{}).pop('gate29',None)
    pm=V.P.planmap(m,ss)
    gate=ss.get('r29',{}).get('gate29')
    if gate and gate['kind']=='ONE_LOT':pm=V.V.OLD.S.gate(m,pm,gate['h'])
    return DATA.lift(t,pm)


def planmap(t,c,s):
    key=('plans',c.id)
    if key in cache(t):return cache(t)[key]
    f,x=c.family,c.x
    if c.kind=='REFERENCE':
        if native(t):out=base(t,s)
        elif c.control in V.Q30.REG:out=V.Q30.S.planmap(t,V.Q30.REG[c.control],s)
        else:out=V.Q31.F.planmap(t,V.Q31.REG[c.control],s)
    elif f in (329,330,333,334,335,336):out=base(t,s,ungated=f==333 and c.control!='C10_ORIGINAL')
    elif f in (331,332):
        ev=micro_events(t,x['window_seconds'],x['standardized_move'],c.control) if f==331 else reversal_events(t,x['excursion_sigma'],x['acceptance_seconds'])
        out={}
        for i,d in ev.items():
            if c.control=='CONTINUE':d=-d
            if c.control=='RANDOM_SIDE':d=1 if V.G.coin('SIDE32',t.und,t.day,i,f)<.5 else -1
            p=plan(t,i,d,'EN'+str(f))
            if p:out[i]=p
    elif f==337:
        m=t.minute_tape24;win=x['entry_window'] if c.control!='AFTERNOON' else '13:00-15:00'
        a,b=win.split('-');lo=sum(int(v)*n for v,n in zip(a.split(':'),(60,1)));hi=sum(int(v)*n for v,n in zip(b.split(':'),(60,1)))
        pm={}
        for i,d in morning_events(m).items():
            if not lo<=m.minute[i]<hi:continue
            if c.control=='RANDOM_SIDE':d=1 if V.G.coin('MORNING32',m.day,i)<.5 else -1
            z=V.P.LATE[m.und];r=replace(z['rule'],start=lo,end=hi,slots=1)
            atr=m.features[r.look][i,4]
            if not np.isfinite(atr) or atr<=0:continue
            p=dict(i=i,d=d,r=r,meta=dict(z['meta'],entry22='EN337'),tag=z['tag'],atr=atr,parent='LEASE',mult=1.,raw22=True)
            if x['C10']=='ON' and not V.V.OLD.S.gate(m,{i:p},1.5):continue
            pm[i]=p
        out=DATA.lift(t,pm)
    elif f==338:
        from families32 import Config,settings,native_settings
        out={i:dict(p,stream32='P') for i,p in base(t,s).items()}
        cc=[]
        if c.control!='IDLE_RESERVE' and x['auxiliary'] in ('MICRO331','BOTH'):cc.append(Config('FIXED_MICRO32',331,dict(window_seconds=60,standardized_move=2.5)))
        if c.control!='IDLE_RESERVE' and x['auxiliary'] in ('MORNING337','BOTH'):cc.append(Config('FIXED_MORNING32',337,dict(entry_window='09:45-11:00',C10='ON')))
        for a in cc:
            for i,p in planmap(t,a,native_settings(a)).items():
                if i not in out:out[i]=dict(p,stream32='AUX32')
    else:raise KeyError(f)
    if f==330 and x['wait_seconds']:
        new={}
        for i,p in out.items():
            v,k=DATA.view(t,i)
            q=None if v is None else V.G.pick_original(v,k,dict(p,i=k),2500,30000)
            if q is None:continue
            j=q['j'];ref=t.q[i,j,3]
            for at_i in range(i+x['wait_seconds'],min(i+11,t.n-1)):
                if not np.isfinite([t.close[i],t.close[at_i],ref,t.q[at_i,j,3]]).all():continue
                good=c.control=='WAIT_ONLY' or p['d']*(t.close[at_i]-t.close[i])>0 and (x['confirmation']=='X_ONLY' or t.q[at_i,j,3]>ref)
                if good:
                    lim=V.L4.E.down(V.L4.ask_of(float(ref))*1.01)
                    chosen=dict(p,**q);chosen.update(i=at_i,limit=lim,origin32=i)
                    new[at_i]=chosen;break
        out=new
    cache(t)[key]=out;return out
