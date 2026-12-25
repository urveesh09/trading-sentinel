import pandas as pd, numpy as np, sqlite3, warnings, json; warnings.filterwarnings('ignore')
m=sqlite3.connect('data/market.db'); d=sqlite3.connect('data/live.db')
L=[0,5e6,2e7,5e7,2e8,1e13]; N=['<50L','.5-2cr','2-5cr','5-20cr','>20cr']
f=pd.read_pickle('livefills.pkl'); f['dv']=[(m.execute("select close*volume from bars where ticker=? and date=?",(x.ticker,x.trade_date)).fetchone() or [np.nan])[0] for x in f.itertuples()]
f['b']=pd.cut(f.dv,L,labels=N); f['prem']=f.walk.fillna(f.entry_price)/f.entry_day_close-1; f['nc']=f.exit_open/f.entry_day_close-1
g=f.groupby('b'); live=pd.DataFrame(dict(n=g.size(),visible_buy_over_ltp=100*g.buy.mean(),buy_over_close=100*g.prem.mean(),n_bid=g.sellbid.count(),open_to_bid=100*g.sellbid.mean(),med=100*g.sellbid.median(),se=100*g.sellbid.std()/g.sellbid.count()**.5)); print(live.round(2).to_string())
A={}
for day,p in d.execute("select day,payload from paf_runs where phase='MATCH'"):
    for t,q in (json.loads(p).get('quotes') or {}).items():
        if str(q.get('last_trade_time'))[:10]==day and q.get('volume') is not None: A[(day,t)]=(q['ohlc']['open'],q['volume'])
for t,day,o,v in d.execute("select ticker,run_date,open_price,auction_volume from edge_overnight_auction_evidence where auction_volume is not null"): A[(day,t)]=(o,v)
r=[]
for (day,t),(o,v) in A.items():
    q=m.execute("select close*volume,volume from bars where ticker=? and date<? order by date desc limit 1",(t,day)).fetchone(); r.append((t,day,o*v,q[0],100*v/q[1]))
a=pd.DataFrame(r,columns='t day val pv share'.split()); a['b']=pd.cut(a.pv,L,labels=N); a['c10_8k']=np.minimum(1,.1*a.val/8300); a['c10_12k']=np.minimum(1,.1*a.val/12500); a['c25_12k']=np.minimum(1,.25*a.val/12500)
print(a.groupby('b').agg(n=('val','size'),auction_med=('val','median'),share_med=('share','median'),c10_8k=('c10_8k','mean'),c10_12k=('c10_12k','mean'),c25_12k=('c25_12k','mean')).round(2).to_string())
e=pd.read_pickle('elig.pkl'); e['b']=pd.cut(e.value,L,labels=N); e['half']=np.where(e.si<e.si.median(),'H1','H2')
g=lambda q:pd.Series(dict(n=len(q),night=100*q.night.mean(),se=100*q.night.std()/len(q)**.5,med=100*q.night.median()))
print(e.groupby('b').apply(g).round(2).to_string()); print(e.groupby(['b','half']).apply(g).round(2)[['n','night']].unstack().to_string()); print(e.assign(k=e.kind.str[:2]).groupby(['b','k']).apply(g).round(2)[['n','night','se']].unstack().to_string())
