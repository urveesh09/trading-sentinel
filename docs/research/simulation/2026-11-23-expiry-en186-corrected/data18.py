"""Existing frozen tapes and cached original decision episodes; no acquisition."""
from copy import deepcopy
from dataclasses import replace
import math
import numpy as np
import round18 as V
X,A,L4=V.X,V.A,V.L4

def config(parent,t):
    if parent=='NATIVE':return A.F.Config('NATIVE17','REF',{},'N','REFERENCE')
    if parent=='LEASE':return A.F.Config('LEASE17','EN180',dict(retry=False,renewal=True,contract_or_allocation=False),'COMBINED')
    return A.F.Config('BANK17','REF',{},'COMBINED','REFERENCE')

def at(t,i,minutes):
    k=int(np.searchsorted(t.minute,float(t.minute[i])-minutes))
    return k if k<=i and t.minute[k]==t.minute[i]-minutes and i-k==minutes else None

def bid(t,i,j):
    v=t.q[i,j,3]
    return L4.bid_of(float(v)) if np.isfinite([v,t.q[i,j,4]]).all() and v>0 and t.q[i,j,4]*.2>=L4.spec_of(t).lot else None

def plans(t,parent):
    key=('PLANS17',parent)
    if key in t.cache17:return t.cache17[key]
    c=config(parent,t);s=A.E.initial();out={};sp=L4.spec_of(t)
    for i in range(t.n-1):
        if not 780<=t.minute[i]<900:continue
        z=A.P.decision(t,i,c,s,2500)
        if z is None:continue
        d,r,m,tag=z
        if not r.start<=t.minute[i]<r.end or not np.isfinite(t.close[i]) or not L4._avail(t,i,d):continue
        mult=r.put_mult if d<0 else r.call_mult
        rm=min(2500/r.slots*mult*r.size_k,2500)
        er=replace(r,max_lots=1 if r.max_lots==1 else min(3,int(round(r.max_lots*mult*r.size_k))))
        q=A.P.pick(sp,t,i,d,er,rm,30000,m,[],c)
        if q is None:continue
        atr=float(t.features[er.look][i,4])
        if not np.isfinite(atr) or atr<=0:continue
        j,n,lim=q
        out[i]=dict(i=i,d=int(d),r=er,meta=deepcopy(m),tag=tag,j=int(j),limit=float(lim),atr=atr,parent=parent)
    t.cache17[key]=out;return out

def shifted(t,i,j,d,contract):
    if contract in ('ORIGINAL','SAME'):return j
    steps=2 if contract=='TWO_NEARER' else 1;sp=L4.spec_of(t)
    if contract=='ONE_OTM':K=t.strikes[j]+d*sp.step
    else:
        if not np.isfinite(t.close[i]):return None
        atm=round(t.close[i]/sp.step)*sp.step
        difference=atm-t.strikes[j]
        K=t.strikes[j]+np.sign(difference)*min(abs(difference),steps*sp.step)
    js=np.flatnonzero((t.strikes==K)&(t.kinds==d))
    return int(js[0]) if len(js)==1 and bid(t,i,int(js[0])) is not None else None

def directional(t,i,d,window=3):
    k=at(t,i,window)
    return bool(k is not None and np.isfinite([t.close[i],t.close[k],t.f[i,3],t.f[k,3]]).all() and min(d*(t.close[i]-t.close[k]),d*(t.f[i,3]-t.f[k,3]))>0)

def strong(t,i,plan,mode):
    k=at(t,i,10);d=plan['d'];j=plan['j']
    if k is None or not np.isfinite(t.f[k:i+1,3]).all():return False
    path=float(abs(np.diff(t.f[k:i+1,3])).sum())
    if not path or abs(t.f[i,3]-t.f[k,3])/path<.55 or not directional(t,i,d,10):return False
    if mode=='EFFICIENCY':return True
    z=at(t,i,3);now=bid(t,i,j);old=bid(t,z,j) if z is not None else None
    if now is None or old is None:return False
    sp=L4.spec_of(t);ask=L4.ask_of(float(t.q[i,j,3]));cost=ask-now+(L4.fee(sp,ask,sp.lot,True)+L4.fee(sp,now,sp.lot,False))/sp.lot
    return now-old>2*cost

def prepare_nulls(books):
    for u,book in books.items():
        if u=='BOTH':continue
        rows=[(t,i,z) for t in book for i,z in plans(t,'BANK').items()]
        for mode in ('EFFICIENCY','EFFICIENCY_NET'):
            flags=np.array([strong(t,i,p,mode) for t,i,p in rows],dtype=bool)
            for seed in range(20261123,20261128):
                shuffled=np.random.default_rng(seed).permutation(flags)
                for (t,i,p),v in zip(rows,shuffled):t.null17[mode,seed,i]=bool(v)

def load():
    books,bindings=X.load()
    for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
        for t in books[u]:t.cache17={};t.null17={}
    books['BOTH']=sorted([*books['NIFTY'],*books['SENSEX']],key=lambda t:t.day)
    assert len({t.day for t in books['BOTH']})==len(books['BOTH'])==260
    return books,bindings
