import pandas as pd, numpy as np, sqlite3, json, warnings; warnings.filterwarnings('ignore')
d=sqlite3.connect('data/live.db'); c=pd.read_pickle('cands.pkl'); feat=c.drop_duplicates(['date','ticker']).set_index(['date','ticker'])
m=sqlite3.connect('data/market.db')
t=pd.read_sql("select * from edge_overnight_paper_trades where status='CLOSED'",d); s=pd.read_sql("select * from edge_overnight_shadow_trades where status='CLOSED'",d)
print('shadow cols',list(s.columns)[:40])
keep=['trade_date','ticker','kind','entry_ltp','entry_price','shares','exit_open','exit_price','exit_bid','net_pnl','costs','entry_day_close','exit_reason','auction_volume']
a=pd.concat([t[[k for k in keep if k in t]].assign(src='book'),s[[k for k in keep if k in s]].assign(src=s.variant)]); a=a.sort_values('src').drop_duplicates(['trade_date','ticker'])
def med20(r):
    q=m.execute("select close*volume,volume from bars where ticker=? and date<? order by date desc limit 20",(r.ticker,r.trade_date)).fetchall(); return pd.Series([np.median([x[0] for x in q]) if q else np.nan,np.median([x[1] for x in q]) if q else np.nan])
a[['med20','medv']]=a.apply(med20,axis=1)
rc={}
for day,j in d.execute("select run_date,summary from edge_overnight_paper_runs where phase='ENTRY'"):
    j=json.loads(j)
    for o in (j.get('opened') or [])+[o for x in (j.get('shadows') or {}).values() for o in (x.get('opened') or [])]:
        if o.get('walked_avg'): rc[(day,o['ticker'])]=(o['walked_avg'],o.get('best_bid'))
a['walk']=[rc.get((x.trade_date,x.ticker),(np.nan,))[0] for x in a.itertuples()]
a['buy']=a.walk.fillna(a.entry_price)/a.entry_ltp-1; a['sellbid']=1-a.exit_bid/a.exit_open; a['night']=a.exit_open/a.entry_ltp-1
a['liq']=pd.cut(a.med20,[0,1.5e6,5e6,2e7,1e8,1e13],labels=['<15 lakh','15-50 lakh','0.5-2 cr','2-10 cr','>10 cr']); a['px']=pd.cut(a.entry_ltp,[0,10,20,35,60])
f=lambda g:pd.Series(dict(n=len(g),night=100*g.night.mean(),buy_real=100*g.buy.mean(),n_exit=g.sellbid.notna().sum(),open_to_bid=100*g.sellbid.mean(),open_to_bid_med=100*g.sellbid.median()))
print(a.groupby('liq').apply(f).round(2)); print(a.groupby('px').apply(f).round(2))
e=pd.read_sql("select * from edge_overnight_auction_evidence",d); print(e.reason.value_counts(dropna=False).to_dict())
e['medv']=[np.median([x[0] for x in m.execute("select volume from bars where ticker=? and date<? order by date desc limit 20",(r.ticker,r.run_date))] or [np.nan]) for r in e.itertuples()]
e['val']=e.open_price*e.auction_volume; e['share']=100*e.auction_volume/e.medv; e['liqcr']=e.medv*e.open_price/1e7
print(e[e.auction_volume.notna()].sort_values('liqcr')[['ticker','run_date','open_price','auction_volume','val','share','liqcr']].round(2).to_string())
el=pd.read_pickle('elig.pkl'); el['liq']=pd.cut(el.med20,[0,1.5e6,5e6,2e7,1e8,1e13],labels=['<15 lakh','15-50 lakh','0.5-2 cr','2-10 cr','>10 cr']); el['px']=pd.cut(el.close,[0,10,20,35,60]); g=lambda q:pd.Series(dict(n=len(q),night=100*q.night.mean(),se=100*q.night.std()/len(q)**.5,med=100*q.night.median(),won1=100*(q.night>.01).mean()))
print('15 months, eligible picks'); print(el.groupby('liq').apply(g).round(2)); print(el.groupby('px').apply(g).round(2)); a.to_pickle('livefills.pkl')
