# counts only: NIFTY index and future minute presence 13:00-15:15 on 2019-22 weekly expiry dates
import sqlite3,json
from collections import Counter
R="C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/"
P=["fno/2026-11-16-sn316/_local/mirror-nifty-2019.sqlite","fno/2026-11-17-sn476/_local/mirror-2020.sqlite","fno/2026-11-17-sn476/_local/mirror-2021E.sqlite","fno/2026-11-16-sn366/_local/mirror-2021L.sqlite","fno/2026-11-16-sn366/_local/mirror-2022.sqlite","fno/2026-11-13-sn186/_local/mirror-2022.sqlite"]
exp=set(r['e'] for r in json.load(open(R+"simulation/2026-11-17-expiry-en/census.json")) if r['u']=='NIFTY')
idx={};fut={}
for p in P:
    c=sqlite3.connect("file:"+R+p+"?mode=ro",uri=True)
    exp|=set(x[0][:10] for x in c.execute("select distinct expiry from candles where kind='option'"))
    for kind,d in (('index',idx),('future',fut)):
        for day,n in c.execute("select substr(datetime,1,10),count(distinct substr(datetime,12,5)) from candles where kind=? and interval='1minute' and substr(datetime,12,5)>='12:00' and substr(datetime,12,5)<'15:15' group by 1",(kind,)):
            d[day]=max(d.get(day,0),n)
for y in ('2019','2020','2021','2022'):
    e=[x for x in exp if x[:4]==y]
    print(y,'expiries known',len(e),'with index day',sum(x in idx for x in e),'idx>=190',sum(idx.get(x,0)>=190 for x in e),'fut>=190',sum(fut.get(x,0)>=190 for x in e),'both',sum(idx.get(x,0)>=190 and fut.get(x,0)>=190 for x in e),'thursday idx days',sum(1 for x in idx if x[:4]==y and __import__('datetime').date.fromisoformat(x).weekday()==3))
