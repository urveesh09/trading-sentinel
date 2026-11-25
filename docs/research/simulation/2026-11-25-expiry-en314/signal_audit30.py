"""Additional independent state-machine audit, no financial scoring or strategy edits.
The frozen picker is reused only to identify the excluded traded strike. Price-response
fits, state transitions and event clocks below are separately implemented.
"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import run30 as Q

def features(t):
    n=t.n;x=t.close;f=t.f[:,3];noise=np.full(n,np.nan);E={W:np.full(n,np.nan) for W in (5,10,15)};D={W:np.zeros(n,int) for W in (3,5,10,15)}
    for i in range(n):
        if i>=21 and t.minute[i-1]-t.minute[i-21]==20:
            a=np.diff(x[i-21:i]);v=np.sqrt(np.mean(a*a))
            if np.isfinite(v) and v>0:noise[i]=v
        for W in (3,5,10,15):
            if i<W or t.minute[i]-t.minute[i-W]!=W:continue
            a=x[i-W:i+1]
            if not np.isfinite(a).all():continue
            D[W][i]=int(np.sign(a[-1]-a[0]))
            if W in E:
                den=np.abs(np.diff(a)).sum()
                if den>0:E[W][i]=abs(a[-1]-a[0])/den
    good=np.isfinite(noise)&(t.minute>=780)&(t.minute<=900);good[-1]=False
    fu=np.zeros(n,int)
    for i in range(3,n):
        if t.minute[i]-t.minute[i-3]==3 and np.isfinite(f[i-3:i+1]).all():fu[i]=int(np.sign(f[i]-f[i-3]))
    return noise,E,D,good,fu

def directional(t,k,e,Z):
    sg,ER,DS,valid,fu=Z;initial=None;sign=0;edge=None;scale=None;pending=None;out={}
    for i in np.flatnonzero(valid):
        p=t.close[i]
        if initial is None:initial=edge=p;scale=sg[i];continue
        if sign==0:
            if abs(p-initial)>=k*scale:sign=int(np.sign(p-initial));edge=p;scale=sg[i]
            continue
        if pending is not None:
            j,d,anchor,threshold=pending
            if i>j+5:pending=None
            elif d*(p-anchor)>=e*threshold:
                if ER[10][i]>=.45 and fu[i]==d:out[int(i)]=d
                pending=None
        edge=max(edge,p) if sign==1 else min(edge,p)
        if sign*(edge-p)>=k*scale:
            sign=-sign;edge=p;scale=sg[i];pending=None
            if e:
                pending=(i,sign,p,scale)
            elif ER[10][i]>=.45 and fu[i]==sign:out[int(i)]=sign
    return out

def reversing(t,N,K,Z):
    noise,ER,DS,valid,fu=Z;ema=None;held=0;prior=0;run=0;extreme=None;scale=None;start=None;streak=0;out={}
    for i,p in enumerate(t.close):
        if not np.isfinite(p):run=0;start=None;continue
        if ema is None:
            if i>=9 and t.minute[i]-t.minute[i-9]==9 and np.isfinite(t.close[i-9:i+1]).all():ema=float(np.mean(t.close[i-9:i+1]))
        else:ema+=(2/11)*(p-ema)
        if not valid[i] or ema is None:continue
        if held==0:
            d=DS[10][i];hit=d!=0 and ER[10][i]>=.6 and fu[i]==d
            run=run+1 if hit and d==prior else 1 if hit else 0;prior=d if hit else 0
            if run==3:held=d;extreme=p;scale=noise[i]
            continue
        extreme=max(extreme,p) if held>0 else min(extreme,p)
        opposite=held*(p-ema)<0 and fu[i]==-held
        if start is None and held*(extreme-p)>=K*scale and opposite:start=i;streak=0
        if start is None:continue
        if i>start+5:start=None;continue
        streak=streak+1 if opposite else 0
        if streak>=N:out[i]=-held;held=run=prior=0;start=None
    return out

def residual_at(t,i,H,skip=None):
    if i<12 or t.minute[i]-t.minute[i-10]!=10 or not np.isfinite(t.close[i-10:i+1]).all():return None
    sp=Q.V.L4.spec_of(t);atm=round(t.close[i]/sp.step)*sp.step;answers=[]
    for K in (atm-sp.step,atm,atm+sp.step):
        if skip is not None and K==skip:continue
        values=[]
        for sign in (1,-1):
            js=np.flatnonzero((t.strikes==K)&(t.kinds==sign))
            if len(js)!=1:break
            j=int(js[0]);row=t.q[i,j];old=t.q[i-H,j]
            # Independent archived one-lot quote eligibility, not the engine bid helper.
            lot=sp.lot
            if not(np.isfinite(row[3]) and row[3]>0 and np.isfinite(row[4]) and row[4]*.2>=lot and np.isfinite(old[3]) and old[3]>0 and np.isfinite(old[4]) and old[4]*.2>=lot):break
            xx=np.diff(t.close[i-11:i]);yy=np.diff(t.q[i-11:i,j,3]);mask=np.isfinite(xx)&np.isfinite(yy)
            xs=xx[mask];ys=yy[mask]
            if len(xs)<8 or sum(xs*xs)<=0:break
            b=sum(xs*ys)/sum(xs*xs);res=ys-b*xs;sd=np.sqrt(np.mean(res*res))
            if sd<=1e-10:break
            values.append((row[3]-old[3]-b*(t.close[i]-t.close[i-H]))/(sd*np.sqrt(H)))
        if len(values)==2:answers.append((values[0]-values[1])/2)
    return None if len(answers)<(2 if skip is not None else 3) else float(np.median(answers))

def response(t,H,z,Z):
    _,_,direction,valid,fu=Z;state=0;streak=low=side=0;out={}
    for i in range(t.n):
        if not valid[i]:streak=low=side=0;continue
        v=residual_at(t,i,H)
        if v is None:streak=low=side=0;continue
        d=1 if v>0 else -1
        if state:
            low=low+1 if abs(v)<.5 else 0
            if low>=2:state=streak=side=0
        if state:continue
        hit=abs(v)>=z and direction[3][i]==d and fu[i]==d
        streak=streak+1 if hit and side==d else 1 if hit else 0;side=d if hit else 0
        if streak>=2:
            plan=Q.S.P.plan(t,i,d,'RESIDUAL_AUDIT','LEASE')
            pick=None if plan is None else Q.S.G.pick(t,i,plan,'ORIGINAL',2500,30000)
            v2=None if pick is None else residual_at(t,i,H,float(t.strikes[pick['j']]))
            if v2 is None or d*v2<z:streak=0;continue
            out[i]=d;state=d;streak=0
    return out

def worker(u):
    books=Q.load();checks=events=0
    for t in books[u]:
        Z=features(t)
        for c in Q.REG.values():
            if c.kind!='CELL' or c.family not in (315,316,317):continue
            x=c.x
            if c.family==315:a=directional(t,x['reversal_sigma'],x['extension_sigma'],Z)
            elif c.family==317:a=reversing(t,x['confirmation_bars'],x['excursion_sigma'],Z)
            else:a=response(t,x['horizon_minutes'],x['residual_z'],Z)
            b=Q.S.events(t,c.family,x)[0]
            assert a==b,(u,t.day,c.id,'event mismatch',sorted(set(a.items())^set(b.items()))[:5])
            checks+=1;events+=len(a)
    return dict(underlying=u,config_days=checks,event_checks=events)

def main():
    Q.verify_freeze()
    with ProcessPoolExecutor(2) as p:rows=list(p.map(worker,['NIFTY','SENSEX']))
    Q.atomic(Q.HERE/'signal-audit30.json',dict(status='PASS',rows=rows,scope='Separate NumPy/scalar implementations of full DC, residual and reversal event states. Frozen picker reused for traded-pair exclusion only. EN314 independent audit is in verify30.'))
    print('SIGNAL AUDIT30 PASS',rows)

if __name__=='__main__':main()
