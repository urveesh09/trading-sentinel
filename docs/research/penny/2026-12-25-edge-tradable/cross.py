import pandas as pd, numpy as np, sqlite3, warnings, time; warnings.filterwarnings('ignore'); t0=time.time()
from simlab.engine import Lab
lab=Lab('prod'); m=lab.market; lo,hi=lab.window({}); d=m.df; d=d[(d.si>=lo-60)&(d.si<=hi+1)].copy(); d['ticker']=d.ticker.astype(str)
g=d.groupby('ticker',sort=False); d['nopen']=g.open.shift(-1); d['nsi']=g.si.shift(-1); d['nhigh']=g.high.shift(-1); d['nclose']=g.close.shift(-1)
d['up']=d.high/d.prev_close-1; d['mx']=g['up'].transform(lambda s:s.shift(1).rolling(60,min_periods=20).max())
d=d[(d.si>=lo)&(d.si<=hi)&(d.nsi==d.si+1)&d.universe.astype(bool)&d.valid_bar.astype(bool)&(d.prev_close.between(5,55))&~d.ticker.str.endswith(('-SM','-ST'))]
d=d[(d.nopen/d.close-1).abs()<=.21]
print('stock-days',len(d),'series',d.ticker.str.extract(r'-(\w+)$')[0].fillna('EQ').value_counts().head(5).to_dict())
for band in (.05,.10,.20):
    lim=(d.prev_close*(1+band)*100+1e-6)//1/100; lock=(d.close>=lim-.011)&(d.close>=d.high-.001)
    print(f'== band {band:.0%}: closed locked {lock.sum()}, close->open {100*(d.nopen/d.close-1)[lock].mean():+.2f}%')
    for dl in (.03,.02,.01,.005):
        L=d.prev_close*(1+band-dl); h=(d.high>=L)&(d.high<=lim+.011)&(d.open<L)
        if band<.2: h&=(d.mx<=band+.006)   # band seen in the stock's own last 60 days
        x=d[h]; L=L[h]; r=x.nopen/L-1; c=x.close/L-1; lk=lock[h]
        print(f' buy at limit-{dl:.1%}: n={len(x):5} to next open {100*r.mean():+.2f}% (med {100*r.median():+.2f}) | to close {100*c.mean():+.2f}% | ended locked {lk.mean():.0%} -> {100*r[lk].mean():+.2f}%, not {100*r[~lk].mean():+.2f}%')
e=pd.read_pickle('elig.pkl'); e['be']=e.ticker.str.contains('-B[EZ]$'); print('eligible picks in BE/BZ',e.be.mean().round(3)); q=sqlite3.connect('data/live.db'); print('live book trades with a series suffix',q.execute("select ticker,count(*) from edge_overnight_paper_trades where ticker like '%-%' group by 1").fetchall()); print(round(time.time()-t0))
