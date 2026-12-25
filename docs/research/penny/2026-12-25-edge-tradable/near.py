import pandas as pd, numpy as np, warnings, time; warnings.filterwarnings('ignore'); t0=time.time()
from simlab.engine import Lab
lab=Lab('prod'); m=lab.market; lo,hi=lab.window({}); d=m.df; d=d[(d.si>=lo-60)&(d.si<=hi+1)].copy(); d['ticker']=d.ticker.astype(str)
g=d.groupby('ticker',sort=False); d['nopen']=g.open.shift(-1); d['nsi']=g.si.shift(-1); d['nclose']=g.close.shift(-1); d['nlow']=g.low.shift(-1)
d['up']=d.high/d.prev_close-1; d['mx']=g['up'].transform(lambda s:s.shift(1).rolling(60,min_periods=20).max())
d=d[(d.si>=lo)&(d.si<=hi)&(d.nsi==d.si+1)&d.universe.astype(bool)&d.valid_bar.astype(bool)&(d.close.between(5,55))&~d.ticker.str.contains(r'-(?:SM|ST|BE|BZ)$')]
d=d[(d.nopen/d.close-1).abs()<=.21]; d['night']=d.nopen/d.close-1; d['half']=np.where(d.si<(lo+hi)//2,'H1','H2')
d['band']=np.select([d.mx<=.056,d.mx<=.106],[.05,.10],.20); lim=(d.prev_close*(1+d.band)*100+1e-6)//1/100; d['gap']=lim/d.close-1
d['liq']=pd.cut(d.med_value20,[0,1.5e6,5e6,2e7,1e13],labels=['<15L','15-50L','.5-2cr','>2cr'])
seller=~((d.close>=d.high*.999)&(d.ret>=.019)); print('EQ stock-nights',len(d),'all-stock night',round(100*d.night.mean(),2))
f=lambda x:pd.Series(dict(n=len(x),night=100*x.night.mean(),se=100*x.night.std()/max(1,len(x))**.5,med=100*x.night.median(),gt1=100*(x.night>.01).mean()))
for nm,q in [('distance to limit, sellers present',d[seller&(d.ret>.02)])]:
    q=q.assign(b=pd.cut(q.gap,[-.01,.005,.01,.02,.03,.05,.1,.3])); print(nm); print(q.groupby(['band','b']).apply(f).dropna().round(2).query('n>=30').to_string())
n=d[seller&(d.gap<.02)&(d.ret>.02)]; print('within 2% of limit'); print(n.groupby(['liq','half']).apply(f).round(2).to_string())
print('day return buckets, liquid >=50 lakh, sellers present'); q=d[seller&(d.med_value20>=5e6)]; q=q.assign(b=pd.cut(q.ret,[-1,-.1,-.05,-.02,0,.02,.05,.08,.12,.16,.21])); print(q.groupby('b').apply(f).round(2).to_string())
d.to_pickle('alleq.pkl'); print(round(time.time()-t0))
