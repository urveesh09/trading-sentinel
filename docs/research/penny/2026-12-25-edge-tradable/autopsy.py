import sys,sqlite3,statistics as st,collections
sys.path.insert(0,'.'); from penny_risk import calc_penny_costs as cost
c=sqlite3.connect(sys.argv[1]+'/onight.db'); c.row_factory=sqlite3.Row
R=[dict(r) for r in c.execute("select * from edge_overnight_paper_trades where status='CLOSED'")]
print(len(R),sorted(R[0]))
for r in R:
    v=r['entry_price']*r['shares']; r['v']=v; r['ret']=100*r['net_pnl']/v; r['slip']=100*(r['entry_price']/r['entry_ltp']-1); r['fee']=100*r['costs']/v
    r['gross']=100*(r['exit_price']/r['entry_price']-1); cl=r['entry_day_close']; r['drift']=100*(cl/r['entry_ltp']-1) if cl else None; r['night']=100*(r['exit_price']/cl-1) if cl else None
    r['spr']=100*(r['entry_ask']-r['entry_bid'])/r['entry_ltp'] if r['entry_ask'] and r['entry_bid'] else None
def m(k,x=R): v=[r[k] for r in x if r[k] is not None]; return st.mean(v) if v else float('nan')
print('per trade in pct, close->open %.2f, 15:20->close %.2f, slippage %.2f, charges %.2f, net %.2f'%(m('night'),m('drift'),m('slip'),m('fee'),m('ret')))
def grp(name,f,x=R):
    g=collections.defaultdict(list)
    for r in x:
        k=f(r)
        if k is not None: g[k].append(r)
    print('--',name)
    for k in sorted(g): q=g[k]; print(f"  {str(k):22} n={len(q):3} net Rs {sum(r['net_pnl'] for r in q):7.0f} per trade {m('ret',q):+.2f}% night {m('night',q):+.2f}% slip {m('slip',q):.2f}% wins {sum(r['net_pnl']>0 for r in q)}")
b=lambda k,e:(lambda r: None if r[k] is None else next((f'<{x}' for x in e if r[k]<x),f'>={e[-1]}'))
grp('kind',lambda r:r['kind']); grp('month',lambda r:r['trade_date'][:7]); grp('price',b('entry_ltp',[5,10,20,35])); grp('slippage',b('slip',[.1,.3,.6,1.0])); grp('spread',b('spr',[.2,.4,.8]))
grp('exit',lambda r:r['exit_reason']); grp('15:20->close',b('drift',[-1,-.2,.2,1])); from datetime import date
grp('weekday',lambda r:date.fromisoformat(r['trade_date']).strftime('%u%a')); grp('ticket',b('v',[5000,7000,9000]))
n=collections.defaultdict(list)
for r in R: n[r['trade_date']].append(r)
nn=sorted((sum(r['net_pnl'] for r in v),d,len(v)) for d,v in n.items()); print('worst nights',nn[:6]); print('best nights',nn[-6:])
R.sort(key=lambda r:r['net_pnl']); print('worst',[(r['trade_date'][5:],r['ticker'],r['kind'],round(r['ret'],1)) for r in R[:8]]); print('best',[(r['trade_date'][5:],r['ticker'],r['kind'],round(r['ret'],1)) for r in R[-10:]])
z=[r for r in R if r['night'] is not None and abs(r['night'])<.06]; print('opened exactly flat',len(z),'net',round(sum(r['net_pnl'] for r in z)))
