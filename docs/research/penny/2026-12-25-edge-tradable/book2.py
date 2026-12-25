"""Fixed-size overnight book on a candidate pool: honest buy and sell costs by the day's traded value."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,'C:/Users/Urveesh/Desktop/trading-sentinel/.git/penny-streamline/python-engine')
from penny_risk import calc_penny_costs
CR=1e7
BUY=[(.5*CR,.0091),(2*CR,.0055),(5*CR,.0043),(20*CR,.0015),(9e99,.0015)]           # paid above the official close, live receipts
GAP=[(.5*CR,.0146),(2*CR,.0122),(5*CR,.0123),(20*CR,.0050),(9e99,.0050)]           # opening price to the 09:17 bid
COV=[(.5*CR,.11),(2*CR,.37),(5*CR,.52),(20*CR,1.),(9e99,1.)]                       # share the opening auction could really take
pick=lambda T,v:next(x for lim,x in T if v<lim)
def run(e,slots,minval=0,rank='list',bank=25000.,honest=True,extra=0.,seed=None,cap=.01,kinds=None):
    q=e[e.value>=minval]; q=q[q.k.isin(kinds)] if kinds else q
    if rank=='value': q=q.sort_values(['si','value'],ascending=[True,False],kind='mergesort')
    elif rank=='strength_value': q=q.assign(s=q.adj.round(4)).sort_values(['si','s','value'],ascending=[True,False,False],kind='mergesort')
    elif rank=='night': q=q.sort_values(['si','night_mean'],ascending=[True,False],kind='mergesort')
    elif rank=='ret': q=q.sort_values(['si','ret'],ascending=[True,False],kind='mergesort')
    elif rank=='random': q=q.sample(frac=1,random_state=seed).sort_values('si',kind='mergesort')
    q=q.drop_duplicates(['si','base']); q=q[q.groupby('si').cumcount()<slots]; out=[]
    for r in q.itertuples(index=False):
        buy=r.close*(1+(pick(BUY,r.value) if honest else .0060)+extra); n=int(min(bank/slots/1.002,cap*r.value)//buy)
        if n<1 or n*buy<.25*bank/slots: continue
        c=pick(COV,r.value) if honest else 1.; sell=r.nopen*(1-.0005-(1-c)*pick(GAP,r.value)*honest)
        cost=calc_penny_costs(buy,sell,n,is_intraday=False); cost=cost if isinstance(cost,(int,float)) else cost.get('total',cost.get('total_costs')); out.append((r.si,r.date,r.ticker,r.k,r.value,n*buy,(sell-buy)*n-cost,cost))
    return pd.DataFrame(out,columns='si date ticker k value v net cost'.split())
def show(t,nights,name):
    if not len(t): return print(name,'no trades')
    d=t.groupby('si').net.sum(); eq=d.cumsum(); dd=(eq.cummax().clip(lower=0)-eq).max(); mo=t.groupby(t.date.astype(str).str[:7]).net.sum(); r=t.net/t.v
    print(f"{name:34} n={len(t):4} net {t.net.sum():8.0f} /trade {100*r.mean():+.2f}% t={r.mean()/r.std()*len(t)**.5:+.1f} win {(t.net>0).mean():.0%} ex-best5 {t.net.sum()-t.net.nlargest(5).sum():8.0f} worst fall {dd:6.0f} months+ {(mo>0).sum()}/{len(mo)}")
