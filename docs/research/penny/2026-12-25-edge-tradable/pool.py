import pandas as pd, numpy as np, sqlite3
c=pd.read_pickle('cands.pkl'); c['night']=c.nopen/c.close-1; c['day2']=c.nclose/c.nopen-1
c=c[c.adj>=.45].copy()
up=(c.close>=c.high*.999)&(c.close/c.prev-1>=.019)
c['why']=np.select([c.sme.astype(bool),c.kind=='MR_mid',up,(c.night.abs()>.2)|c.night.isna()],['sme','MR_mid','day_high','badgap'],'ok')
print(c.why.value_counts().to_dict()); e=c[c.why=='ok'].copy(); e=e.drop_duplicates(['si','base'])
print('eligible/day',len(e)/e.si.nunique(),'adj1',(e.adj>=.9999).mean(), 'adj>=.8',(e.adj>=.8).sum(),'n',len(e))
f=lambda x:f"n={len(x):5} night mean {100*x.night.mean():+.2f}% med {100*x.night.median():+.2f}% next day {100*x.day2.mean():+.2f}%"
for lab,q in [('all eligible',e),('tied 1.0',e[e.adj>=.9999]),('.8-1',e[(e.adj>=.8)&(e.adj<.9999)]),('.6-.8',e[(e.adj>=.6)&(e.adj<.8)]),('.45-.6',e[e.adj<.6])]: print(lab,f(q))
e['lr']=e.groupby('si').cumcount()
print('first 3 in list',f(e[e.lr<3]),'| next 3',f(e[(e.lr>=3)&(e.lr<6)]),'| 7-10',f(e[(e.lr>=6)&(e.lr<10)]))
t=e[e.adj>=.9999]; t=t[t.groupby('si').si.transform('size')>3].copy(); t['k']=t.groupby('si').cumcount(); print('days with >3 eligible ties',t.si.nunique(),'| first 3 by name',f(t[t.k<3]),'| other tied',f(t[t.k>=3]))
e.to_pickle('elig.pkl')
d=sqlite3.connect('data/live.db'); x=pd.read_sql("select * from edge_overnight_paper_trades where status='CLOSED'",d); print('live strength =1.0:',(x.strength>=.9999).sum(),'of',len(x))
r=[]
import json
for day,s in d.execute("select run_date,summary from edge_overnight_paper_runs where phase='ENTRY' order by 1"):
    o=[p['ticker'] for p in (json.loads(s).get('opened') or [])]; r.append((day[5:],o,o==sorted(o)))
print('nights where picks came out in alphabetical order',sum(a[2] for a in r if len(a[1])==3),'of',sum(len(a[1])==3 for a in r),'(1 in 6 expected)'); print(r[-8:])
y=x[x.capacity_exit_net.notna()]; print('exit check n',len(y),'booked',round(y.net_pnl.sum()),'if sold only against real auction size',round(y.capacity_exit_net.sum())); print(y.capacity_basis.value_counts().to_dict())
print('at 09:17 bid',round(x[x.exit_bid_net.notna()].exit_bid_net.sum()),'vs booked',round(x[x.exit_bid_net.notna()].net_pnl.sum()),'n',x.exit_bid_net.notna().sum())
