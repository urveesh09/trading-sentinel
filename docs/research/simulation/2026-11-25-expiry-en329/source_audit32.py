"""Independent native event-map and local response-fit implementation.

Uses frozen observation arrays,not SIG.sample/stats/sigma or response internals.
No P&L is recomputed here. Run events before money;filled-fit diagnostics after score.
"""
from collections import Counter
import math
import numpy as np
import run32 as Q


def observations(t,k,span,lag=0):
    first=k-span-lag;last=k-lag
    if first<0:return None
    v=np.asarray([t.close[n] for n in range(first,last+1,5)],float)
    good=np.isfinite(v)
    if not good[0] or not good[-1] or sum(good)<.9*len(v):return None
    if any(not good[n] and not good[n+1] for n in range(len(v)-1)):return None
    changes=[v[n]-v[n-1] for n in range(1,len(v)) if good[n] and good[n-1]]
    return v,changes


def micro(t,W,h,ignore_future=False):
    events={};active=previous=consecutive=below=0
    for k in range(t.n-1):
        if int(t.seconds24[k])%5 or t.minute[k]<780 or t.minute[k]>=900:continue
        a=observations(t,k,W);b=observations(t,k,180,5)
        if a is None or b is None or k<30:previous=consecutive=below=0;continue
        path=sum(abs(x) for x in a[1]);noise=math.sqrt(sum(x*x for x in b[1])/len(b[1])) if b[1] else 0
        if path<=0 or noise<=0:previous=consecutive=below=0;continue
        change=a[0][-1]-a[0][0];direction=int(np.sign(change));eff=abs(change)/path
        if active:
            below=below+1 if eff<.45 else 0
            if below>=2 or direction!=active:active=previous=consecutive=below=0
        if active:continue
        future=t.f[k,3]-t.f[k-30,3]
        eligible=direction!=0 and abs(change)/(noise*math.sqrt(W/5))>=h and eff>=.60
        eligible=eligible and (ignore_future or np.isfinite(future) and direction*future>0)
        consecutive=consecutive+1 if eligible and previous==direction else 1 if eligible else 0
        previous=direction if eligible else 0
        if consecutive>=2:events[k]=direction;active=direction;previous=consecutive=below=0
    return events


def reversals(t,threshold,seconds):
    found={};episode=None;blocked_until=0
    for k in range(t.n-1):
        clock=int(t.seconds24[k]);x=t.close[k]
        if clock%5 or not 780<=t.minute[k]<900:continue
        if not np.isfinite(x):
            if episode is not None:episode['entered']=None
            continue
        if episode is None:
            if clock<blocked_until:continue
            a=observations(t,k-5,300);b=observations(t,k,180,5)
            if a is None or b is None or not b[1]:continue
            sg=math.sqrt(sum(v*v for v in b[1])/len(b[1]))
            if sg<=0:continue
            upper=float(np.nanmax(a[0]));lower=float(np.nanmin(a[0]));delta=threshold*sg*math.sqrt(12)
            side=1 if x>=upper+delta else -1 if x<=lower-delta else 0
            if side:episode=dict(direction=side,upper=upper,lower=lower,start=clock,entered=None,n=0)
            continue
        inside=episode['lower']<=x<=episode['upper']
        if clock-episode['start']>30 or episode['entered'] is not None and not inside:
            episode=None;blocked_until=clock+300;continue
        if inside:
            d=-episode['direction'];vals=[t.close[k-10],t.f[k,3],t.f[k-30,3]] if k>=30 else [float('nan')]
            good=np.isfinite(vals).all() and d*(x-t.close[k-10])>0 and d*(t.f[k,3]-t.f[k-30,3])>0
            if not good:episode['entered']=None;episode['n']=0;continue
            if episode['entered'] is None:episode['entered']=clock
            episode['n']+=1
            if clock-episode['entered']>=seconds and episode['n']>=2:
                found[k]=d;episode=None;blocked_until=clock+300
    return found


def fit(t,i,j,model):
    is_native=getattr(t,'native32',False);m=t.minute_tape24 if is_native else t;k=Q.DATA.minute_index(t,i) if is_native else i
    if k<31:return None
    xx=np.asarray(m.close[k-31:k]);op=np.asarray(m.q[k-31:k,j,3]);dx=xx[1:]-xx[:-1];dy=op[1:]-op[:-1]
    good=np.isfinite(dx)&np.isfinite(dy);x=dx[good];y=dy[good]
    if len(x)<24 or not np.isfinite([t.close[i],m.close[k-3]]).all() or x@x<=0:return None
    sigma=float(np.std(x,ddof=1))
    if sigma<=1e-10:return None
    velocity=max(-3*sigma,min(3*sigma,float((t.close[i]-m.close[k-3])/3)))
    if model=='LINEAR30':
        b=np.linalg.lstsq(x[:,None],y,rcond=None)[0]
        return dict(prediction=2*float(b[0])*velocity,beta=list(map(float,b)),rows=len(x),condition=1.)
    design=np.column_stack((x,x*x));means=design.mean(0);scales=design.std(0,ddof=1)
    if np.any(scales<=1e-10):return None
    scaled=(design-means)/scales
    if np.linalg.matrix_rank(np.column_stack((np.ones(len(x)),scaled)))<3:return None
    penalty=1. if model=='QUADRATIC_RIDGE1' else 10.
    A=np.vstack((scaled,math.sqrt(penalty)*np.eye(2)));Y=np.r_[y-y.mean(),[0.,0.]]
    beta=np.linalg.lstsq(A,Y,rcond=None)[0];future=(np.array([velocity,velocity*velocity+sigma*sigma])-means)/scales
    return dict(prediction=2*(float(y.mean())+float(future@beta)),beta=beta.tolist(),means=means.tolist(),scales=scales.tolist(),
                rows=len(x),condition=float(np.linalg.cond(A)),intercept=float(y.mean()))


def event_audit():
    total=Counter()
    for u,d in Q.native_keys():
        t=Q.DATA.load(u,d)
        for c in Q.REG.values():
            if c.kind!='CELL' or c.family not in (331,332):continue
            if c.family==331:
                a=Q.S.micro_events(t,c.x['window_seconds'],c.x['standardized_move'])
                b=micro(t,c.x['window_seconds'],c.x['standardized_move'])
            else:
                a=Q.S.reversal_events(t,c.x['excursion_sigma'],c.x['acceptance_seconds'])
                b=reversals(t,c.x['excursion_sigma'],c.x['acceptance_seconds'])
            assert a==b,(c.id,u,d);total['complete_event_maps']+=1;total['events']+=len(a)
    Q.V.atomic(Q.HERE/'source-events32.json',dict(status='PASS',**total,scope='Independent full EN331/332 event maps on all five supplied sessions;no strategy money read.'))
    print('SOURCE EVENTS32 PASS',dict(total))


def fitted_audit():
    Q.verify_freeze();ix=Q.V.read(Q.HERE/'ledger-index32.json');rows={};from verify32 import records
    for key,item in ix.items():
        cid,lane,u,controller=key.split('|');c=Q.REG[cid]
        if c.family!=333 or c.kind!='CELL':continue
        ts={(a,d):Q.DATA.load(a,d) for a,d in Q.native_keys(u)} if lane=='SECOND' else {(t.und,t.day):t for t in Q.minute_books()[u]}
        z=Q.V.read(Q.CACHE/item['file'])
        for arm,d in records(z):
            t=ts[d['und'],d['day']]
            for g in d['groups']:
                a=g['positions'][0];i=a['decision_i'];j=a['j'];identity=(cid,lane,t.und,t.day,i,j)
                if identity in rows:continue
                meta=fit(t,i,j,c.x['model']);actual=Q.S.response(t,i,j,c.x['model'])
                assert meta is not None and actual is not None and abs(meta['prediction']-actual)<1e-6
                rows[identity]=dict(config=cid,lane=lane,underlying=t.und,date=t.day,i=i,j=j,**meta)
    Q.V.atomic(Q.HERE/'_local/model-diagnostics32.json.gz',list(rows.values()))
    Q.V.atomic(Q.HERE/'source-fits32.json',dict(status='PASS',unique_filled_fits=len(rows),sha256=Q.V.sha(Q.HERE/'_local/model-diagnostics32.json.gz')))
    print('SOURCE FITS32 PASS',len(rows))


if __name__=='__main__':
    import sys
    fitted_audit() if len(sys.argv)>1 and sys.argv[1]=='fits' else event_audit()
