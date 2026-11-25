"""Causal actual-contract features. All fits match the immutable33 boundary."""
import math
import numpy as np
from dataclasses import replace
import round34 as R


def memo(t):
    z=t.__dict__.setdefault('cache34',{})
    if 'CLOCK_OK34' not in z:
        step=1/60 if getattr(t,'native32',False) else 1
        assert np.allclose(np.diff(t.minute),step,rtol=0,atol=1e-8),'Irregular tape requires explicit aligned missing rows'
        z['CLOCK_OK34']=True
    return z
def minute(t,i):return (t.minute_tape24,R.DATA.minute_index(t,i)) if getattr(t,'native32',False) else (t,i)


def adjacent(t,i,W):
    if i<W or not np.isfinite(t.close[i-W:i+1]).all():return None
    return np.diff(t.close[i-W:i+1])


def direction(t,i,W=3,futures=True):
    r=adjacent(t,i,W)
    if r is None:return None
    d=int(np.sign(r.sum()))
    if not d:return None
    if futures:
        f=t.f[i-W:i+1,3]
        if not np.isfinite(f).all() or d*(f[-1]-f[0])<=0:return None
    return d


def er(t,i,W):
    r=adjacent(t,i,W)
    return None if r is None or abs(r).sum()<=0 else float(abs(r.sum())/abs(r).sum())


def sigma(t,i):
    if i<21:return None
    a=t.close[i-21:i];r=np.diff(a);ok=np.isfinite(r)
    if ok.sum()<16:return None
    z=float(np.sqrt(np.mean(r[ok]**2)));return z if z>0 else None


def forecast(t,i,j,W=10,decay='MIN_NEGATIVE',H=2):
    if getattr(t,'native32',False):
        p=R.Q33.response(t,i,j,W,decay);return None if p is None else p*H/2
    key=('prediction',i,j,W,decay,H)
    if key not in memo(t):
        p=R.Q33.response(t,i,j,W,decay);memo(t)[key]=None if p is None else p*H/2
    return memo(t)[key]


def prices(t,i,j):
    raw=t.q[i,j,3]
    if not np.isfinite(raw) or raw<=0:return None
    A,B=R.V.L4.ask_of(float(raw)),R.V.L4.bid_of(float(raw));sp=R.V.L4.spec_of(t);L=sp.lot
    C=(A-B)*L+R.V.L4.fee(sp,A,L,True)+R.V.L4.fee(sp,B,L,False)
    return dict(ask=A,bid=B,cost=C,lot=L)


def edge(t,i,j,H=2,W=10,decay='MIN_NEGATIVE'):
    q=prices(t,i,j);p=forecast(t,i,j,W,decay,H)
    return None if q is None or p is None else dict(q,pred=p,ratio=p*q['lot']/q['cost'])


def raw_plan(t,i,d,label):
    z=R.V.P.LATE[t.und];r=replace(z['rule'],start=780,end=900,slots=1)
    a=t.features[r.look][i,4]
    if not np.isfinite(a) or a<=0:return None
    return dict(i=int(i),d=int(d),r=r,meta=dict(z['meta'],entry22=label),tag=z['tag'],atr=float(a),parent='LEASE',mult=1.,raw22=True)


def choose(t,i,d,cap=2500):
    if cap<=0:return None
    key=('choice',i,d,round(cap,2),getattr(t,'scope34',None))
    if key not in memo(t):
        p=raw_plan(t,i,d,'ECON34')
        q=None if p is None else R.V.G.pick_original(t,i,p,cap,30000)
        if q is None:memo(t)[key]=None
        else:
            z=dict(p,**q);z['limit']=R.V.L4.E.down(R.V.L4.ask_of(float(t.q[i,z['j'],3]))*1.01)
            z.update(frozen34=True,source_minute34=int(i));memo(t)[key]=z
    p=memo(t)[key];return None if p is None else dict(p,meta=dict(p['meta']))


def seal(t,i,d,label,cap=2500,H=2,cost=True):
    p=choose(t,i,d,cap)
    if p is None:return None
    e=edge(t,i,p['j'],H)
    if cost and (e is None or e['ratio']<1.5):return None
    p.update(source34=label,edge34=e);return p


def limit(t,i,j,retain):
    e=edge(t,i,j)
    if e is None:return None
    sp=R.V.L4.spec_of(t);L=sp.lot;T=max(0,e['bid']+e['pred'])
    def net(A):return (T-A)*L-R.V.L4.fee(sp,A,L,True)-R.V.L4.fee(sp,T,L,False)
    e0=net(e['ask'])
    if e0<=0:return None
    top=R.V.L4.E.down(e['ask']*1.02)
    while top>0 and net(top)<retain*e0-1e-9:top=round(top-.05,2)
    return None if top<=0 else dict(limit=top,terminal=T,initial_net=e0,retained=retain,economics=e)
