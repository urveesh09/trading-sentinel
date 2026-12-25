import warnings; warnings.filterwarnings('ignore')
import pandas as pd,numpy as np,pickle,sqlite3,json; from book2 import *
q,_,e=pickle.load(open('causal.pkl','rb')); eo,to=pickle.load(open('older.pkl','rb')); t=run(e,2,5*CR)
def an(t,e,name):
    a=t.merge(e[['si','ticker','night','ret','close','adj']],on=['si','ticker']); print('=====',name,len(a),round(a.net.sum()))
    g=lambda k:a.groupby(k).agg(n=('net','size'),wins=('net',lambda x:(x>0).sum()),net=('net','sum'),night=('night',lambda x:100*x.mean())).round(2)
    a['quarter']=pd.PeriodIndex(a.date,freq='Q').astype(str); a['move']=pd.cut(a.ret,[-1,0,.05,.08,.12,.21]); a['price']=pd.cut(a.close,[0,10,20,35,60]); a['traded']=pd.cut(a.value/CR,[5,10,20,50,1e6]); a['day']=pd.to_datetime(a.date).dt.day_name().str[:3]
    for k in ('quarter','k','move','price','traded','day'): print(g(k).T.to_string())
    s=a.sort_values('net'); print('worst',[(r.date,r.ticker,round(r.net),round(100*r.night,1)) for r in s.head(5).itertuples()]); print('best',[(r.date,r.ticker,round(r.net),round(100*r.night,1)) for r in s.tail(5).itertuples()]); print('gross',round((a.net+a.cost).sum()),'charges',round(a.cost.sum()))
an(to,eo,'2024-25'); an(t,e,'2025-26')
for nm,x,y in (('2024-25',eo,to),('2025-26',e,t)):
    z=[run(x,2,5*CR,'random',seed=i).net.sum() for i in range(20)]; v=run(x,2,5*CR,'value').net.sum(); print(nm,'other orders of the same picks: random mean',round(np.mean(z)),'min',round(min(z)),'max',round(max(z)),'most traded first',round(v))
b=pd.concat([to.assign(si=to.si+1e5),t]); n=b.groupby('si').net.sum(); print('both windows: trades',len(b),'net',round(b.net.sum()),'night t',round(n.mean()/n.std()*len(n)**.5,2),'without best 10',round(b.net.sum()-b.net.nlargest(10).sum()))
d=sqlite3.connect('data/live.db'); m=sqlite3.connect('data/market.db'); L=pd.read_sql("select * from edge_overnight_paper_trades where status='CLOSED'",d)
L['val']=[(m.execute('select close*volume from bars where ticker=? and date=?',(r.ticker,r.trade_date)).fetchone() or [np.nan])[0] for r in L.itertuples()]; L['big']=L.val>=5*CR; L['v']=L.entry_price*L.shares
print('LIVE book',L.groupby('big').agg(n=('net_pnl','size'),wins=('net_pnl',lambda x:(x>0).sum()),booked=('net_pnl','sum'),n_bid=('exit_bid_net','count'),at_0917=('exit_bid_net','sum')).round(0).to_string()); k=L[L.exit_bid_net.notna()]; print('same trades booked',k.groupby('big').net_pnl.sum().round(0).to_dict())
k=L[L.capacity_exit_net.notna()]; print('auction-size check',k.groupby('big').agg(n=('net_pnl','size'),booked=('net_pnl','sum'),real=('capacity_exit_net','sum')).round(0).to_string())
