# Version34b checker-only recovery;original source/logs retained.
"""Separately written full raw event maps and least-squares response arithmetic.

Reuses immutable prices and the shipped original contract picker/fee schedule;
does not call new source state machines to construct expected event maps.
"""
from collections import Counter
import math,sys
import numpy as np
import run34 as Q


def obs(t,i,n):
    a=t.close[i-n:i+1]
    return a if i>=n and len(a)==n+1 and np.isfinite(a).all() else None


def side(t,i,W=3,f=True):
    a=obs(t,i,W)
    if a is None:return None
    d=int(np.sign(a[-1]-a[0]))
    if not d:return None
    b=t.f[i-W:i+1,3]
    return d if not f or np.isfinite(b).all() and d*(b[-1]-b[0])>0 else None


def forecast(t,i,j,W=10,decay=True):
    key=('AUDIT_FIT',i,j,W,decay)
    if key in Q.EC.memo(t):return Q.EC.memo(t)[key]
    out=None
    if i>=W+1:
        dx=np.diff(t.close[i-W-1:i]);dy=np.diff(t.q[i-W-1:i,j,3]);ok=np.isfinite(dx)&np.isfinite(dy)
        if ok.sum()>=math.ceil(.8*W) and np.isfinite([t.close[i],t.close[i-3]]).all():
            xx,yy=dx[ok],dy[ok];sd=float(np.std(xx,ddof=1))
            if sd>1e-10 and float(xx@xx)>0:
                beta=float(np.linalg.lstsq(xx[:,None],yy,rcond=None)[0][0]);drift=min(0,float(np.median(yy-beta*xx))) if decay else 0.
                v=min(3*sd,max(-3*sd,(t.close[i]-t.close[i-3])/3));out=2*(beta*v+drift)
    Q.EC.memo(t)[key]=out;return out


def ratio(t,i,j,H=2,W=10,decay=True):
    pred=forecast(t,i,j,W,decay);raw=t.q[i,j,3]
    if pred is None or not np.isfinite(raw) or raw<=0:return None
    sp=Q.R.V.L4.spec_of(t);a=Q.R.V.L4.ask_of(float(raw));b=Q.R.V.L4.bid_of(float(raw));L=sp.lot
    cost=(a-b)*L+Q.R.V.L4.fee(sp,a,L,True)+Q.R.V.L4.fee(sp,b,L,False)
    return pred*H/2*L/cost


def pick(t,i,d,cap):
    p=Q.EC.choose(t,i,d,cap)
    return None if p is None else int(p['j'])


def valid(t,i):return 780<=t.minute[i]<900


def econ(t,cap,H=2,f=True):
    key=('AUDIT_ECON',cap,H,f,getattr(t,'scope34',None))
    if key in Q.EC.memo(t):return Q.EC.memo(t)[key]
    found={};state=False;prior_side=None;reset_count=0;prior_contract=None
    for k in range(22,t.n-1):
        d=side(t,k,f=f)
        if d is None:reset_count=0;continue
        if prior_side is not None and d!=prior_side:state=False;reset_count=0
        prior_side=d;j=pick(t,k,d,cap)
        if j is None:reset_count=0;continue
        a,b=ratio(t,k,j,H),ratio(t,k-1,j,H)
        if a is None or b is None:reset_count=0;continue
        if j!=prior_contract:reset_count=0
        prior_contract=j;reset_count=reset_count+1 if a<1 else 0
        if reset_count>=2:state=False
        if not state and a>=1.5 and b<1.5:
            state=True
            if valid(t,k):found[k]=(d,j)
    Q.EC.memo(t)[key]=found;return found


def expected(t,c,cap):
    f,x=c.family,c.x;out={}
    def emit(k,d):
        j=pick(t,k,d,cap)
        if j is not None and valid(t,k) and ratio(t,k,j) is not None and ratio(t,k,j)>=1.5:out[k]=(d,j)
    if f==344:return econ(t,cap,x['horizon_minutes'],x['futures_agreement']=='ON')
    if f==346:
        for k,(d,j) in econ(t,cap).items():
            a=obs(t,k,10);past=t.close[k-5:k]
            if a is None or not np.isfinite(past).all():continue
            den=float(abs(np.diff(a)).sum());eff=abs(a[-1]-a[0])/den if den else 0
            if eff<x['setup_ER10'] or d*(a[-1]-a[0])<=0:continue
            lo,hi=min(past),max(past)
            if hi<=lo:continue
            loc=(t.close[k]-lo)/(hi-lo)
            if not(.75<=loc<=1 if d>0 else 0<=loc<=.25):continue
            if x['placement']=='EARLY_INSIDE':out[k]=(d,j);continue
            for n in range(k+1,min(k+3,t.n-1)):
                if not valid(t,n) or side(t,n)!=d:break
                if t.close[n]>hi if d>0 else t.close[n]<lo:emit(n,d);break
    elif f==347:
        seeds=econ(t,cap)
        for k,(d,j) in seeds.items():
            origin=t.close[k];peak=origin;start=None;inside=None;excursion=None
            for n in range(k+1,min(k+16,t.n-1)):
                if not valid(t,n) or n in seeds and seeds[n][0]!=d:break
                if not np.isfinite([t.close[n],t.f[n,3],t.f[n-1,3]]).all():break
                j=pick(t,n,d,cap)
                if j is None:break
                current,previous=ratio(t,n,j),ratio(t,n-1,j)
                if current is None or previous is None:break
                if start is None:
                    peak=max(peak,t.close[n]) if d>0 else min(peak,t.close[n]);movement=d*(peak-origin)
                    if movement<=0:continue
                    pull=d*(peak-t.close[n])/movement
                    if pull<.2 or current>=1:continue
                    start=n;excursion=movement
                if t.minute[n]-t.minute[start]>x['pause_minutes']:break
                pull=d*(peak-t.close[n])/excursion
                if pull>x['max_retracement']:break
                if .2<=pull<=x['max_retracement'] and inside is None:inside=float(t.minute[n])
                ready=inside is not None and t.minute[n]-inside>=1
                if ready and d*(t.close[n]-t.close[n-1])>0 and d*(t.f[n,3]-t.f[n-1,3])>0 and current>=1.5 and previous<1.5:
                    out[n]=(d,j);break
    elif f==348:
        episode=None;cool=-1e9
        for k in range(22,t.n-1):
            clock=float(t.minute[k]);v=t.close[k]
            if episode is None:
                if clock<cool:continue
                changes=np.diff(t.close[k-21:k]);good=np.isfinite(changes)
                scale=math.sqrt(float(np.mean(changes[good]**2))) if good.sum()>=16 else 0
                if scale<=0 or not np.isfinite([v,t.close[k-1]]).all():continue
                r=v-t.close[k-1]
                if abs(r)>=2.5*scale:episode=dict(at=clock,pre=t.close[k-1],end=v,d=int(np.sign(r)),accepted=None,last=None)
                continue
            if clock-episode['at']>6:episode=None;cool=clock+6;continue
            if not np.isfinite(v):episode['accepted']=episode['last']=None;continue
            if episode['d']*(v-episode['end'])>0:episode=None;cool=clock+6;continue
            d=-episode['d'];level=episode['end']+x['shock_retracement']*(episode['pre']-episode['end'])
            if d*(v-level)<0:episode['accepted']=None;episode['last']=clock;continue
            if episode['accepted'] is None or episode['last'] is None or clock-episode['last']>1.01:episode['accepted']=clock
            episode['last']=clock
            if clock-episode['accepted']<x['acceptance_minutes']:continue
            if not np.isfinite([t.close[k-1],t.f[k,3],t.f[k-1,3]]).all():episode['accepted']=None;continue
            if d*(v-t.close[k-1])<=0 or d*(t.f[k,3]-t.f[k-1,3])<=0:continue
            emit(k,d);episode=None;cool=clock+6
    elif f==349:
        running=False;prev=None;reset=0
        for k in range(22,t.n-1):
            a=obs(t,k,18)
            if a is None:prev=None;reset=0;continue
            changes=np.diff(a);recent=changes[-3:];old=changes[:-3];den=float(np.mean(old**2));ss=float(sum(recent**2))
            if den<=0 or ss<=0:prev=None;reset=0;continue
            vr=float(np.mean(recent**2)/den);con=float(max(recent**2)/ss)
            reset=reset+1 if vr<1 else 0
            if reset>=2:running=False
            crossing=prev is not None and prev<x['variance_ratio']<=vr;prev=vr
            if running or not crossing:continue
            running=True;d=side(t,k);path=sum(abs(recent));eff=abs(sum(recent))/path if path else 0
            if d is not None and eff>=.60 and con<=x['max_concentration']:emit(k,d)
    elif f==350:
        occupied=False;last_direction=None;reset=0;last_strike=None;W=x['change_window_minutes']
        strikes=np.unique(t.strikes)
        for k in range(max(22,W+1),t.n-1):
            d=side(t,k)
            if d is None:reset=0;continue
            if last_direction is not None and d!=last_direction:occupied=False;reset=0
            last_direction=d
            Ks=[K for K in strikes if sum(t.strikes==K)>=2]
            if not Ks or not np.isfinite(t.close[k-W]):continue
            K=sorted(Ks,key=lambda K:(abs(K-t.close[k-W]),K))[0];js={int(t.kinds[j]):j for j in np.where(t.strikes==K)[0]}
            if not(1 in js and -1 in js):continue
            def condition(n):
                cp=t.q[n,js[1],3]-t.q[n-W,js[1],3];pp=t.q[n,js[-1],3]-t.q[n-W,js[-1],3]
                if not np.isfinite([cp,pp]).all():return None
                direc=d*(cp-pp)/2;common=(cp+pp)/2
                return direc>0 and direc>=x['dominance']*max(common,0)
            a,b=condition(k),condition(k-1)
            if a is None or b is None:reset=0;continue
            if K!=last_strike:reset=0
            last_strike=K;reset=reset+1 if not a else 0
            if reset>=2:occupied=False
            if not occupied and a and not b:occupied=True;emit(k,d)
    elif f==351:
        occupied=False;reset=0;oldj=None;oldd=None
        for k in range(32,t.n-1):
            d=side(t,k)
            if d is None:reset=0;continue
            if oldd is not None and d!=oldd:occupied=False;reset=0
            oldd=d;j=pick(t,k,d,cap)
            if j is None:reset=0;continue
            a=[ratio(t,k,j,W=W,decay=False) for W in (10,30)];b=[ratio(t,k-1,j,W=W,decay=False) for W in (10,30)]
            if any(v is None for v in a+b):reset=0;continue
            if j!=oldj:reset=0
            oldj=j;reset=reset+1 if max(a)<1 else 0
            if reset>=2:occupied=False
            if occupied or not any(aa>=x['cost_hurdle'] and bb<x['cost_hurdle'] for aa,bb in zip(a,b)):continue
            occupied=True
            if all(v>=x['cost_hurdle'] for v in a) or x['disagreement_action']=='ONE_LOT':
                if valid(t,k):out[k]=(d,j)
    else:raise KeyError(f)
    return out


def main():
    total=Counter();sh=__import__('hashlib').sha256();books=[]
    for u,b in Q.R.Q32.minute_books().items():
        if u in ('NIFTY','SENSEX'):books+=b
    books += [Q.R.DATA.load(u,d).minute_tape24 for u,d in Q.R.Q32.native_keys()]
    cs=[c for c in Q.REG.values() if c.kind=='CELL' and c.family in (344,346,347,348,349,350,351)]
    for n,t in enumerate(books,1):
        t.scope34=1
        for c in cs:
            wanted=expected(t,c,2500);actual={i:(p['d'],p['j']) for i,p in Q.S.new_map(t,c,2500).items()}
            assert wanted==actual,(c.id,t.und,t.day,'source map mismatch',sorted(wanted.keys()^actual.keys())[:6])
            total['maps']+=1;total['events']+=len(actual);sh.update(str([c.id,t.und,t.day,sorted(actual.items())]).encode())
        if n%20==0:print('source dates',n,flush=True)
    Q.R.atomic(Q.HERE/'source-audit34.json',dict(status='PASS',**total,sha256=sh.hexdigest(),scope='All primary new minute source maps on260old+5supplied dates;independent state and least-squares arithmetic,shared original picker/fees. No new P&L.'))
    print('SOURCE34 PASS',dict(total))


def post():
    from verify32 import records
    Q.verify_freeze();ix=Q.R.read(Q.HERE/'ledger-index34.json');seen=set();total=Counter()
    minute={(t.und,t.day):t for u,b in Q.R.Q32.minute_books().items() if u in ('NIFTY','SENSEX') for t in b}
    native={};sh=__import__('hashlib').sha256()
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=Q.REG[cid]
        if c.kind!='CELL' or c.family not in (344,345,346,347,348,349,350,351):continue
        for arm,d in records(Q.R.read(Q.CACHE/item['file'])):
            cap=min(2500,d['bank']['budget']/100,d['bank']['opening']/100);tk=d['und'],d['day'];signature=(cid,lane,*tk,cap)
            if signature in seen:continue
            seen.add(signature)
            if lane=='MINUTE':t=minute[tk]
            else:
                if tk not in native:native[tk]=Q.R.DATA.load(*tk)
                t=native[tk].minute_tape24
            c0=Q.REG['EN344:0004'] if c.family==345 else c
            t.scope34=1;want=expected(t,c0,cap);actual={i:(p['d'],p['j']) for i,p in Q.S.new_map(t,c,cap).items()}
            assert want==actual,(signature,'stateful-cap raw source map mismatch')
            total['maps']+=1;total['events']+=len(actual);sh.update(str([signature,sorted(actual.items())]).encode())
        print('source budgets',cid,flush=True)
    Q.R.atomic(Q.HERE/'source-post34b.json',dict(status='PASS',**total,sha256=sh.hexdigest(),scope='Independent complete raw maps for every actual main-score source day/lane/opening-cap combination;not a rewritten management engine.'))
    print('SOURCE34 POST PASS',dict(total))


if __name__=='__main__':post() if len(sys.argv)>1 and sys.argv[1]=='post' else main()
