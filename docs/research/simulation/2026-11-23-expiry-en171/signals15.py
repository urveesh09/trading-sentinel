"""Completed-prefix strike episodes and same-event contract ranking."""
from dataclasses import replace
import math
import numpy as np
import round15 as V
import families15 as F
R=V.R14;L4=R.E.L4

def at(t,i,w):
    k=int(np.searchsorted(t.minute,float(t.minute[i])-w))
    return k if k<=i and t.minute[k]==t.minute[i]-w else None

def contracts(t,depth=2):
    k=int(np.searchsorted(t.minute,780))
    if k>=t.n or not np.isfinite(t.close[k]):return []
    step=L4.spec_of(t).step;K=round(t.close[k]/step)*step
    lookup={(float(s),int(d)):j for j,(s,d) in enumerate(zip(t.strikes,t.kinds))}
    return [(lookup[(float(K+d*z*step),d)],d) for d in (1,-1) for z in range(depth+1) if (float(K+d*z*step),d) in lookup]

def premium(t,i,j,mode):
    k=at(t,i,2)
    if k is None or i-k!=2:return False
    a=t.q[k:i+1,j,3]
    if not np.isfinite(a).all() or min(a)<=0:return False
    bids=[L4.bid_of(x) for x in a]
    if mode=='MONOTONE_2':return bids[0]<bids[1]<bids[2]
    sp=L4.spec_of(t);return (bids[-1]-bids[0])*sp.lot>R.E.lab10.costs1(sp,t,i,j)

def accepted(t,c):
    key=('ACCEPT',F.signature(c))
    if key in t.cache15:return t.cache15[key]
    x=c.settings;ctl=x.get('control','');out=np.zeros(t.n,np.int8);meta={};seen=set();live=[]
    for i in range(max(31,int(np.searchsorted(t.minute,780))+1),t.n):
        if t.minute[i]>=900:break
        candidates=[];active=[]
        for e in live:
            age=t.minute[i]-e['minute'];j=e['j'];d=e['d'];sig=t.sigma15[i]
            if age>x['deadline_bars']:continue
            if not np.isfinite([t.close[i],t.f[i,3],sig]).all() or sig<=0:continue
            ix=d*(t.close[i]-e['K']);fx=d*(t.f[i,3]-e['B']-e['K']);band=.5*sig
            if ctl!='DELAY_ONLY' and min(ix,fx)<-band:continue
            accept=False
            if ctl=='DELAY_ONLY':accept=age>=(2 if x['acceptance']=='CLOSE_HOLD' else 3)
            elif x['acceptance']=='CLOSE_HOLD':
                e['held']=e.get('held',0)+1 if min(ix,fx)>=0 and t.minute[i]-e.get('last',t.minute[i]-1)==1 else 0
                accept=e['held']>=2
            else:
                stage=e.get('stage',0)
                if stage==0 and ix>band:e['stage']=1
                elif stage==1 and abs(ix)<=band:e['stage']=2
                elif stage==2 and min(ix,fx)>band:accept=True
            e['last']=float(t.minute[i])
            proof=ctl in ('NO_PREMIUM','DELAY_ONLY') or premium(t,i,j,x['premium_proof'])
            if ctl=='NO_ACCEPTANCE':accept=True
            if accept and proof and np.isfinite(t.q[i,j,3]) and L4.reserve(L4.spec_of(t),L4.ask_of(t.q[i,j,3]),1)<=1250 and L4._avail(t,i,d):
                candidates.append((abs(ix),e['K'],j,d,e))
            else:active.append(e)
        live=active
        if candidates:
            _,_,j,d,e=min(candidates,key=lambda z:z[:2]);out[i]=d;meta[i]=dict(forced_j14=int(j),event15=dict(inception=e['i'],strike=e['K'],basis=e['B'],accepted=i,delay=float(t.minute[i]-e['minute'])))
        for j,d in contracts(t):
            if j in seen:continue
            s=float(t.strikes[j]);a=t.f[i-10:i,3]-t.close[i-10:i]
            if not np.isfinite([t.close[i-1],t.close[i],t.f[i,3],*a]).all():continue
            B=float(np.median(a))
            if d*(s-t.close[i-1])>0 and d*(s-t.close[i])<=0 and d*(s-(t.f[i,3]-B))<=0:
                seen.add(j);live.append(dict(i=i,minute=float(t.minute[i]),j=int(j),d=d,K=s,B=B,stage=0,held=0))
    t.cache15[key]=(out,meta);return out,meta

def entries(t,c):
    if c.family=='EN174':return R.P.crossing(t,__import__('policies15').template('CROSS'))
    if c.settings.get('control')=='RANDOM':return t.null15[c.id]
    return accepted(t,c)

def rank(t,i,d,x,room,cash,r,control='',seed=20261123):
    sp=L4.spec_of(t);valid=[];sigma=t.sigma15[i]
    if not np.isfinite(sigma) or sigma<=0:return None
    lookup={(float(K),int(dd)):j for j,(K,dd) in enumerate(zip(t.strikes,t.kinds))}
    for j,dd in contracts(t,x['max_otm_steps']):
        if dd!=d or not np.isfinite(t.q[i,j,3]) or t.q[i,j,3]<=0:continue
        ask=L4.ask_of(t.q[i,j,3]);lim=L4.E.down(ask*(1+r.chase));reserve=L4.reserve(sp,lim,1)
        if reserve>min(room,cash,1250):continue
        K=float(t.strikes[j]);lo=lookup.get((K-sp.step,d));hi=lookup.get((K+sp.step,d))
        if lo is None or hi is None:continue
        a,b=float(t.q[i,lo,3]),float(t.q[i,hi,3])
        if not np.isfinite([a,b]).all() or min(a,b)<=0:continue
        slope=d*(a-b)/(2*sp.step)
        if not 0<=slope<=1:continue
        score=slope*x['shock_noise']*sigma*sp.lot-R.E.lab10.costs1(sp,t,i,j)
        objective=score/reserve if x['objective']=='NET_PER_RESERVE' else score
        valid.append(dict(j=int(j),K=K,reserve=reserve,ask=ask,score=objective,slope=slope))
    if not valid:return None
    if control=='RANDOM':return sorted(valid,key=lambda a:a['K'])[int(R.P.OLD.P11.coin('RANK15',seed,t.day,i)*len(valid))%len(valid)]['j']
    if control=='NEAREST':return min(valid,key=lambda a:(abs(a['K']-t.close[i]),a['reserve'],a['K']))['j']
    if control=='CHEAPEST':return min(valid,key=lambda a:(a['reserve'],a['K']))['j']
    return min(valid,key=lambda a:(-a['score'],a['reserve'],a['K']))['j']

def prepare_nulls(books,reg):
    for book in books.values():
        for t in book:t.null15={};t.state_null15={}
        for c in reg:
            if c.family=='EN177' and c.settings.get('control')=='PERMUTED':
                W=c.settings['efficiency_window'];panels=[]
                for t in book:
                    key=('REGIME_PANEL',W)
                    if key not in t.cache15:
                        a=np.full((t.n,2),np.nan)
                        for i in range(W,t.n):
                            k=at(t,i,W)
                            if k is None or i-k!=W or not np.isfinite(t.f[k:i+1,3]).all():continue
                            path=float(abs(np.diff(t.f[k:i+1,3])).sum())
                            if path>0:a[i]=[abs(t.f[i,3]-t.f[k,3])/path,float(t.f[i,3]-t.f[k,3])]
                        t.cache15[key]=a
                    panels.append(t.cache15[key])
                rng=np.random.default_rng(c.settings['seed']);order=rng.permutation(len(book))
                for k,t in enumerate(book):
                    src=book[order[k]];a=np.full((t.n,2),np.nan)
                    if np.array_equal(src.minute,t.minute):a=panels[order[k]].copy()
                    else:
                        lookup={int(m):i for i,m in enumerate(src.minute)}
                        for i,m in enumerate(t.minute):
                            if int(m) in lookup:a[i]=panels[order[k]][lookup[int(m)]]
                    t.state_null15[c.id]=a
                continue
            if c.family!='EN173' or c.settings.get('control')!='RANDOM':continue
            b=replace(c,settings={k:v for k,v in c.settings.items() if k not in ('control','seed')});groups={}
            for t in book:
                a,m=accepted(t,b);loc=np.flatnonzero(a);groups.setdefault(len(loc),[]).append((t,a,m,loc))
            rng=np.random.default_rng(c.settings['seed'])
            for n,rows in groups.items():
                order=rng.permutation(len(rows))
                for k,(t,a,m,loc) in enumerate(rows):
                    out=a.copy();meta={};sides=rows[order[k]][1][rows[order[k]][3]]
                    for z,i in enumerate(loc):
                        d=int(sides[z]);K=t.strikes[m[int(i)]['forced_j14']];js=np.flatnonzero((t.strikes==K)&(t.kinds==d))
                        if len(js)!=1:out[i]=0;continue
                        out[i]=d;meta[int(i)]=dict(m[int(i)],forced_j14=int(js[0]))
                    t.null15[c.id]=(out,meta)
