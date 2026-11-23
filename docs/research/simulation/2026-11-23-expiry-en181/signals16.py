"""Causal refresh of a strike ladder; fixed global admission caps remain."""
from dataclasses import replace
import numpy as np
import round16 as V
import families16 as F
import signals15 as S
import policies15 as P
R=V.R15.R;L4=R.E.L4

def entries(t,c):
    ctl=c.settings.get('control','')
    if ctl=='FIXED_1300':return R.P.crossing(t,P.template('CROSS'))
    if ctl=='RANDOM':return t.null16[c.id]
    key=('REFRESH16',F.signature(c))
    if key in t.cache16:return t.cache16[key]
    x=c.settings;out=np.zeros(t.n,np.int8);meta={};sp=L4.spec_of(t);lookup={(float(k),int(d)):j for j,(k,d) in enumerate(zip(t.strikes,t.kinds))};anchor=None;current=[];seen=set();back={}
    start=int(np.searchsorted(t.minute,780))
    for i in range(start,t.n):
        minute=float(t.minute[i])
        if minute>=900:break
        refresh=780+int((minute-780)//x['refresh'])*x['refresh']
        if anchor!=refresh:
            if minute!=refresh or not np.isfinite(t.close[i]):current=[];anchor=refresh;continue
            K=round(t.close[i]/sp.step)*sp.step;current=[]
            for d in (1,-1):
                for z in range(3):
                    j=lookup.get((float(K+d*z*sp.step),d))
                    if j is not None and np.isfinite(t.q[i,j,3]) and t.q[i,j,3]>0:current.append((j,d))
            anchor=refresh;continue  # Newly selected contracts cannot trigger on their anchor observation.
        if i<31:continue
        basis=t.f[i-10:i,3]-t.close[i-10:i]
        if not np.isfinite([*basis,t.close[i-1],t.close[i],t.f[i,3],t.sigma15[i]]).all() or t.sigma15[i]<=0:continue
        B=float(np.median(basis));options=[]
        for j,d in current:
            K=float(t.strikes[j]);ix=d*(t.close[i]-K);fx=d*(t.f[i,3]-B-K)
            if j in seen:
                rearm=x['rearm']=='CONFIRMED' and ctl!='NO_REARM'
                good=max(ix,fx)<=-t.sigma15[i]
                back[j]=back.get(j,0)+1 if good and t.minute[i]-t.minute[i-1]==1 else 0
                if rearm and back[j]>=2:seen.remove(j);back[j]=0
                else:continue
            if not (d*(t.close[i-1]-K)<0 and min(ix,fx)>=0):continue
            if ctl!='NO_PREMIUM' and not S.premium(t,i,j,x['proof']):continue
            if L4.reserve(sp,L4.ask_of(t.q[i,j,3]),1)>1250 or not L4._avail(t,i,d):continue
            options.append((abs(ix),K,j,d))
        if options:
            _,K,j,d=min(options);seen.add(j);out[i]=d;meta[i]=dict(forced_j14=int(j),refresh16=float(anchor))
    t.cache16[key]=(out,meta);return out,meta

def prepare_nulls(books,reg):
    for u,book in books.items():
        if u=='BOTH':continue
        for c in reg:
            if c.family!='EN183' or c.settings.get('control')!='RANDOM':continue
            base=replace(c,settings={k:v for k,v in c.settings.items() if k not in ('control','seed')});groups={}
            for t in book:
                a,m=entries(t,base);loc=np.flatnonzero(a);groups.setdefault(len(loc),[]).append((t,a,m,loc))
            rng=np.random.default_rng(c.settings['seed'])
            for n,rows in groups.items():
                order=rng.permutation(len(rows))
                for k,(t,a,m,loc) in enumerate(rows):
                    out=a.copy();mm={};sides=rows[order[k]][1][rows[order[k]][3]]
                    for z,i in enumerate(loc):
                        d=int(sides[z]);K=t.strikes[m[int(i)]['forced_j14']];js=np.flatnonzero((t.strikes==K)&(t.kinds==d))
                        if len(js)!=1:out[i]=0;continue
                        out[i]=d;mm[int(i)]=dict(m[int(i)],forced_j14=int(js[0]))
                    t.null16[c.id]=(out,mm)
