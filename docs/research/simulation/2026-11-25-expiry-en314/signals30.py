"""Causal new event sources. No access to future outcomes, ledgers or day labels."""
from dataclasses import replace
import json, math
import numpy as np
import round30 as V
P, G, D, L4 = V.V.P23, V.V.G, V.D, V.L4

def cache(t): return t.__dict__.setdefault('cache30', {})

def window(t, i, n, series=None):
    if i < n or abs(float(t.minute[i] - t.minute[i-n]) - n) > 1e-7: return None
    a = np.asarray(t.close if series is None else series)[i-n:i+1]
    return a if len(a) == n+1 and np.isfinite(a).all() else None

def sigma(t, i):
    a = window(t, i-1, 20) if i else None
    if a is None: return None
    v = float(np.sqrt(np.mean(np.diff(a)**2)))
    return v if v > 0 else None

def er(t, i, W):
    a = window(t, i, W)
    if a is None: return None
    den = float(np.abs(np.diff(a)).sum())
    return abs(float(a[-1]-a[0]))/den if den > 0 else None

def direction(t, i, W):
    a = window(t, i, W)
    return None if a is None or a[-1] == a[0] else (1 if a[-1] > a[0] else -1)

def future(t, i, d, W=3):
    a = window(t, i, W, t.f[:,3])
    return a is not None and d*float(a[-1]-a[0]) > 0

def eligible(t, i): return i < t.n-1 and 780 <= float(t.minute[i]) <= 900 and sigma(t,i) is not None

def level(t, x):
    W, a = x['window_minutes'], x['entry_ER']; out = {}; log = []; state = 0; reads = 0; below = 0; pending = 0
    for i in range(t.n):
        E = er(t,i,W); d = direction(t,i,W)
        if not eligible(t,i) or E is None or d is None:
            reads = below = 0; pending = 0
            continue
        if state:
            below = below+1 if E < a-.15 else 0
            if below >= 2 or d != state: log.append(dict(i=i,event='RESET',d=state)); state=0; reads=0; pending=0
        if state: continue
        ok = E >= a and future(t,i,d)
        reads = reads+1 if ok and pending == d else 1 if ok else 0
        pending = d if ok else 0
        if reads >= 2:
            out[i] = d; state=d; log.append(dict(i=i,event='LEVEL',d=d)); reads=0; below=0
    return out, log

def dc(t, x):
    k, e = x['reversal_sigma'], x['extension_sigma']; out={}; log=[]; leg=0; extreme=None; sg=None; init=None; wait=None
    for i in range(t.n):
        if not eligible(t,i): continue
        px=float(t.close[i])
        if init is None: init=extreme=px; sg=sigma(t,i); continue
        if leg == 0:
            if abs(px-init) >= k*sg:
                leg=1 if px>init else -1; extreme=px; sg=sigma(t,i)
            continue
        if wait is not None:
            j,d,p0,s0=wait
            if i-j>5: log.append(dict(i=i,event='EXPIRE',confirmation=j)); wait=None
            elif d*(px-p0) >= e*s0:
                E=er(t,i,10)
                if E is not None and E>=.45 and future(t,i,d): out[i]=d; log.append(dict(i=i,event='DC_ENTRY',confirmation=j,d=d))
                wait=None
        extreme=max(extreme,px) if leg>0 else min(extreme,px)
        if -leg*(px-extreme) >= k*sg:
            leg=-leg; log.append(dict(i=i,event='DC_CONFIRM',d=leg,extreme=extreme)); extreme=px; sg=sigma(t,i); wait=None
            if e == 0:
                E=er(t,i,10)
                if E is not None and E>=.45 and future(t,i,leg): out[i]=leg; log.append(dict(i=i,event='DC_ENTRY',confirmation=i,d=leg))
            else: wait=(i,leg,px,sg)
    return out,log

def residual(t,i,H,exclude=None,raw=False):
    if i < 12 or window(t,i,10) is None: return None
    sp=L4.spec_of(t); K=round(t.close[i]/sp.step)*sp.step; vals=[]
    for strike in (K-sp.step,K,K+sp.step):
        if exclude is not None and strike == float(t.strikes[exclude]): continue
        pair=[]
        for d in (1,-1):
            js=np.flatnonzero((t.strikes==strike)&(t.kinds==d))
            if len(js)!=1: break
            j=int(js[0]); px=t.q[i-11:i+1,j,3]
            if len(px)!=12 or D.bid(t,i,j) is None or D.bid(t,i-H,j) is None: break
            # Fit ends at t-1; current information is used only for the innovation.
            dp=np.diff(px[:-1]); dx=np.diff(t.close[i-11:i]); ok=np.isfinite(dp)&np.isfinite(dx)
            if ok.sum()<8 or float(dx[ok]@dx[ok])<=0: break
            beta=float(dx[ok]@dp[ok]/(dx[ok]@dx[ok])); rr=dp[ok]-beta*dx[ok]; sd=float(np.sqrt(np.mean(rr**2)))
            if not sd>1e-10 or not np.isfinite(t.q[i-H,j,3]): break
            val=float(t.q[i,j,3]-t.q[i-H,j,3])-(0 if raw else beta*float(t.close[i]-t.close[i-H]))
            pair.append(val/(sd*math.sqrt(H)))
        if len(pair)==2: vals.append((pair[0]-pair[1])/2)
    if len(vals)<(2 if exclude is not None else 3): return None
    return float(np.median(vals))

def response(t,x,control=''):
    out={}; log=[]; state=0; reads=below=0; pending=0
    for i in range(t.n):
        if not eligible(t,i): reads=below=0; pending=0; continue
        z=residual(t,i,x['horizon_minutes'],raw=control=='RAW_PAIR')
        if z is None: reads=below=0; pending=0; continue
        d=1 if z>0 else -1
        if state:
            below=below+1 if abs(z)<.5 else 0
            if below>=2: state=0; reads=0; pending=0
        if state: continue
        hit=abs(z)>=x['residual_z'] and direction(t,i,3)==d and future(t,i,d)
        reads=reads+1 if hit and pending==d else 1 if hit else 0; pending=d if hit else 0
        if reads>=2:
            if control!='FULL_BASKET':
                p=P.plan(t,i,d,'RESIDUAL30','LEASE')
                q=None if p is None else G.pick(t,i,p,'ORIGINAL',2500,30000)
                z2=None if q is None else residual(t,i,x['horizon_minutes'],q['j'],control=='RAW_PAIR')
                if z2 is None or d*z2<x['residual_z']: log.append(dict(i=i,event='LEAVE_OUT_REFUSE')); reads=0; continue
            out[i]=d; state=d; reads=0; log.append(dict(i=i,event='RESIDUAL',d=d))
    return out,log

def reversal(t,x,control=''):
    out={}; log=[]; trend=0; prior=0; ready=0; peak=None; sg=None; cand=None; ema=None
    for i in range(t.n):
        if not np.isfinite(t.close[i]): ready=0; cand=None; continue
        px=float(t.close[i]); a=window(t,i,9)
        ema=(float(np.mean(a)) if a is not None else None) if ema is None else ema+(2/11)*(px-ema)
        if not eligible(t,i) or ema is None: continue
        if trend==0:
            d=direction(t,i,10); E=er(t,i,10); ok=d is not None and E is not None and E>=.6 and future(t,i,d)
            ready=ready+1 if ok and d==prior else 1 if ok else 0; prior=d if ok else 0
            if ready>=3: trend=d; peak=px; sg=sigma(t,i); log.append(dict(i=i,event='ESTABLISHED',d=d))
            continue
        peak=max(peak,px) if trend>0 else min(peak,px)
        damage=-trend*(px-peak)>=x['excursion_sigma']*sg
        opposite=-trend*(px-ema)>0 and future(t,i,-trend)
        if cand is None and damage and opposite: cand=[i,0]
        if cand is not None:
            if i-cand[0]>5: log.append(dict(i=i,event='REV_EXPIRE')); cand=None; continue
            cand[1]=cand[1]+1 if opposite else 0
            if cand[1]>=x['confirmation_bars']:
                d=-trend if control!='CONTINUATION' else trend; out[i]=d
                log.append(dict(i=i,event='REVERSAL',d=d,prior=trend)); trend=ready=prior=0; cand=None
    return out,log

FIXED={
 'LEVEL10_060':(314,dict(window_minutes=10,entry_ER=.6)),
 'DC15_050':(315,dict(reversal_sigma=1.5,extension_sigma=.5)),
 'RESIDUAL2_Z2':(316,dict(horizon_minutes=2,residual_z=2)),
 'REVERSAL2_K2':(317,dict(confirmation_bars=2,excursion_sigma=2)),
}

def events(t,n,x,control=''):
    key=json.dumps(['EVENTS',n,x,control if control in ('RAW_PAIR','FULL_BASKET','CONTINUATION') else ''],sort_keys=True)
    cc=cache(t)
    if key not in cc: cc[key]={314:level,315:dc,316:lambda t,x:response(t,x,control),317:lambda t,x:reversal(t,x,control)}[n](t,x)
    return cc[key]

def fixed(t,name):
    n,x=FIXED[name]; return events(t,n,x)

def plans(t,ev,label='NEW30',control=''):
    if control=='RANDOM_SIDE': ev={i:1 if G.coin('SIDE30',t.und,t.day,int(i))<.5 else -1 for i in ev}
    return P.build(t,ev,label,'LEASE')

def composite(t):
    a,_=fixed(t,'LEVEL10_060'); b,_=fixed(t,'REVERSAL2_K2'); out=dict(a)
    for i,d in b.items():
        if i in out and out[i]!=d: out.pop(i)
        else: out[i]=d
    return out

def planmap(t,c,s):
    if c.kind=='REFERENCE':
        old=V.OLD.REG[c.control]; return V.OLD.S.planmap(t,old,V.OLD.F.settings(old))
    n,x=c.family,c.x; key=json.dumps(['PM',c.id,s.get('r30')],sort_keys=True); cc=cache(t)
    if key in cc:return cc[key]
    if n in (319,320,321):
        if n==319: old='EN313:0008' if x['parent']=='EN313:0008' else 'REF29:L'
        elif n==320: old='EN299:0005' if x['concurrent_campaigns']==2 else 'EN299:0002'
        else: old='REF29:L'
        pm=V.OLD.S.planmap(t,V.OLD.REG[old],V.OLD.F.settings(V.OLD.REG[old]))
    elif 314<=n<=317:
        ev,_=events(t,n,x,c.control); pm=plans(t,ev,'EN'+str(n),c.control)
    elif n==318: pm=plans(t,fixed(t,'LEVEL10_060')[0],'EN318')
    elif n in (322,323):
        ev=fixed(t,x['source'])[0] if n==322 else composite(t)
        aux=plans(t,ev,'AUX30')
        if n==323 and x['cost_gate']=='ON': aux=V.OLD.S.gate(t,aux,1.5)
        if s['r30'].get('auxiliary'):
            aux={i:dict(p,stream29='AUX30',stream22='N',role29='NEW30') for i,p in aux.items()}
            old=V.OLD.REG['REF29:L']; primary=V.OLD.S.planmap(t,old,V.OLD.F.settings(old))
            # L keeps same-bar priority, preserving the inherited one-plan-per-bar contract.
            pm=dict(aux); pm.update({i:dict(p,stream29='L30',stream22='N',role29='L30') for i,p in primary.items()})
        else: pm=aux
    else: raise KeyError(c.id)
    cc[key]=pm; return pm
