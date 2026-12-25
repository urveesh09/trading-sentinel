import sys,time,pickle; t0=time.time()
import numpy as np, pandas as pd
from simlab.engine import Lab
import simlab.paths as p; p.use_engine(); import penny_edge_engine as pee
lab=Lab('prod'); print('loaded',round(time.time()-t0)); m=lab.market; lo,hi=lab.window({}); print(m.sessions[lo],m.sessions[hi],hi-lo+1)
rows=[]
for si in range(lo,hi+1):
    f=m.day(si); f=f[f['universe'].to_numpy()].set_index('ticker'); d=lab.signals.day(si); reg=lab.signals.regime(si); best={}
    for r in d.itertuples(index=False):
        if r.ticker not in f.index: continue
        adj=pee.adjust_strength_for_regime(r,reg)
        if r.ticker not in best or adj>best[r.ticker][0]: best[r.ticker]=(adj,r.signal_subtype,r.strength)
    order=sorted(best.items(),key=lambda x:-x[1][0])
    for k,(t,(adj,kind,raw)) in enumerate(order):
        b=f.loc[t]; n=m.bar(t,si+1)
        rows.append(dict(si=si,date=m.sessions[si],ticker=t,rank=k,adj=adj,raw=raw,kind=kind,pref=reg.preferred_signal,close=b.close,open=b.open,high=b.high,low=b.low,prev=b.prev_close,ret=b.ret,clv=b.clv,rvol=b.rvol,night_mean=b.night_mean,nights=b.nights,near_hi20=b.near_hi20,value=b.value,med20=b.med_value20,ret5=b.ret5,ret20=b.ret20,atr=b.atr14_pct,rng=b.range_pct,up5=b.up_days5,sme=b.is_sme,base=b.base,nopen=n.open if n else np.nan,nclose=n.close if n else np.nan,nhigh=n.high if n else np.nan,nlow=n.low if n else np.nan))
c=pd.DataFrame(rows); c.to_pickle('cands.pkl'); print(len(c),round(time.time()-t0))
g=c[c.adj>=.45].groupby('si'); top=c[c.adj>=.9999].groupby('si').size().reindex(range(lo,hi+1),fill_value=0)
print('candidates a day',g.size().median(),' tied at exactly 1.0: median',top.median(),'mean',round(top.mean(),1),'days with 4+ tied',(top>=4).mean().round(2))
