import pandas as pd, numpy as np, sqlite3, json, warnings; warnings.filterwarnings('ignore')
d=sqlite3.connect('data/live.db'); m=sqlite3.connect('data/market.db'); A={}
def add(day,t,q):
    v=q.get('volume'); o=(q.get('ohlc') or {}).get('open'); ts=str(q.get('last_trade_time') or '')
    if v is not None and o: A.setdefault((day,t),(float(o),float(v),ts[11:]))
for day,p in d.execute("select day,payload from paf_runs where phase='MATCH'"):
    for t,q in (json.loads(p).get('quotes') or {}).items():
        if str(q.get('last_trade_time'))[:10]==day: add(day,t,q)
n1=len(A)
for t,day,o,v in d.execute("select ticker,run_date,open_price,auction_volume from edge_overnight_auction_evidence where auction_volume is not null"): A[(day,t)]=(o,v,'ev')
r=[]
for (day,t),(o,v,ts) in A.items():
    q=m.execute("select close*volume,volume from bars where ticker=? and date<? order by date desc limit 20",(t,day)).fetchall()
    if q: r.append((t,day,o,v,o*v,np.median([x[0] for x in q]),np.median([x[1] for x in q]),ts))
a=pd.DataFrame(r,columns='t day o v val med20 medv ts'.split()); print(n1,len(a)); L=[0,1.5e6,5e6,2e7,1e8,1e13]; N=['<15L','15-50L','.5-2cr','2-10cr','>10cr']
a['liq']=pd.cut(a.med20,L,labels=N); print(a.groupby('liq').val.describe(percentiles=[.25,.5,.75]).round(0)[['count','25%','50%','75%']])
for need in (8300,12500): a['c10']=np.minimum(1,.1*a.val/need); a['c25']=np.minimum(1,.25*a.val/need); a['c100']=np.minimum(1,a.val/need); print('ticket',need); print(a.groupby('liq')[['c10','c25','c100']].mean().round(2))
f=pd.read_pickle('livefills.pkl'); f=f[f.entry_day_close.notna()&(f.entry_day_close>0)].copy(); f['prem']=f.walk.fillna(f.entry_price)/f.entry_day_close-1; f['book']=f.entry_price/f.entry_day_close-1; f['nclose']=f.exit_open/f.entry_day_close-1
f['liq']=pd.cut(f.med20,L,labels=N); g=f.groupby('liq'); print(pd.DataFrame(dict(n=g.size(),visible_ask_over_close=100*g.prem.mean(),se=100*g.prem.std()/g.size()**.5,booked_over_close=100*g.book.mean(),live_close_to_open=100*g.nclose.mean())).round(2))
x=f[f.sellbid.notna()]; g=x.groupby('liq'); print(pd.DataFrame(dict(n=g.size(),bid=100*g.sellbid.mean(),win=100*g.sellbid.apply(lambda s:s.clip(-.05,.05).mean()),se=100*g.sellbid.std()/g.size()**.5)).round(2))
