import sqlite3,sys,json,collections,statistics as st
c=sqlite3.connect(sys.argv[1]+'/onight.db'); c.row_factory=sqlite3.Row
rows={(r['trade_date'],r['ticker']):dict(r) for r in c.execute("select * from edge_overnight_paper_trades")}
basis=collections.Counter(); out=[]; oppor=[]
for d,s in c.execute("select run_date,summary from edge_overnight_paper_runs where phase='ENTRY' order by 1"):
    j=json.loads(s)
    for o in j.get('opened') or []:
        lv=o.get('ask_levels') or []; n=o['shares']; left=n; v=0
        for p,q in lv:
            t=min(left,q); v+=t*p; left-=t
            if left<=0: break
        basis[o.get('price_basis')]+=1
        if lv and left<=0:
            r=rows.get((d,o['ticker'])); vw=v/n; out.append((d,o['ticker'],o['entry_ltp'],vw,o['entry_price'],o.get('best_bid'),n,r and r['net_pnl'],r and r['status']))
print(basis, len(out))
f=lambda x:round(100*st.mean(x),3)
print('booked above LTP %',f([e/l-1 for _,_,l,v,e,*_ in out]),' real visible-ask cost above LTP %',f([v/l-1 for _,_,l,v,e,*_ in out]))
print('extra charged by the paper rule Rs',round(sum((e-v)*n for _,_,l,v,e,b,n,*_ in out)),'on',len(out),'trades')
mid=[(v/((b+v)/2)-1) for _,_,l,v,e,b,*_ in out if b]; print('half spread at ask %',f(mid))
sk=collections.Counter(); 
for d,s in c.execute("select run_date,summary from edge_overnight_paper_runs where phase='ENTRY'"):
    for x in json.loads(s).get('skipped') or []: sk[x.get('reason')]+=1
print('skipped',sk.most_common(12))
ev=c.execute("select e.*,t.shares,t.entry_price from edge_overnight_auction_evidence e left join edge_overnight_paper_trades t on t.ticker=e.ticker and t.exit_date=e.run_date").fetchall()
print('auction volume vs our shares',[(r['ticker'],r['auction_volume'],r['shares']) for r in ev if r['shares']])
