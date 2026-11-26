"""Post-diagnostic instrument/support audit; no price-selected trading strategy."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
import numpy as np
import investigate39 as D
from investigate39 import Q,label37

HERE=D.HERE


def main():
    assert (HERE/'diagnostic.json').exists() and not (HERE/'feasibility.json').exists()
    ix=Q.read(Q.PREV/'action-label-index.json');out={}
    for u,book in Q.Run.books().items():
        count=Counter();touch_dates=defaultdict(set);complete_before=Counter();morning=0;foreign=set()
        for t in book:
            eligible=(t.minute>=780)&(t.minute<=885)&((t.minute-780)%3==0)
            for i in np.flatnonzero(eligible):
                if not np.isfinite(t.close[i]):count['index_missing_clocks']+=1;continue
                sp=Q.R.L4.spec_of(t)
                for side in (1,-1):
                    count['direction_clocks']+=1
                    known=[j for j in range(len(t.symbols)) if t.kinds[j]==side]
                    for mode in ('ATM','ITM1'):
                        candidates=known if mode=='ATM' else [j for j in known if side*(t.close[i]-t.strikes[j])>=sp.step]
                        if not candidates:count[mode+'|no_declared_strike']+=1;continue
                        j=min(candidates,key=lambda j:abs(t.strikes[j]-t.close[i]))
                        row=t.q[i,j]
                        if not np.isfinite(row).all() or row[3]<=0:count[mode+'|missing_current_bar']+=1;continue
                        if int(row[4]*.2)//sp.lot<1:count[mode+'|insufficient_current_capacity']+=1;continue
                        ask=D.up(float(row[3])+D.half(float(row[3])));limit=D.down(ask*1.01)
                        reserve=limit*sp.lot+D.charge(sp,limit,True)+sp.order+.01
                        count[mode+'|current_observed_with_capacity']+=1
                        for cap in (2500,5000,10000):count[f'{mode}|fits_{cap}']+=int(reserve<=cap)
            mask=(t.minute>=585)&(t.minute<=765)
            full=np.isfinite(t.close[mask]).sum()>=171 and np.isfinite(t.f[mask,3]).sum()>=171 and np.isfinite(t.q[mask,:,3]).any(axis=1).sum()>=171
            morning+=int(full)
            foreign.update(s for s in t.symbols if not s.startswith(t.und+'-'+t.day+'-'))
            p=label37.CACHE/ix[u+'|'+t.day]['file']
            for a in Q.read(p)['actions']:
                if not a['grid']:continue
                z=a['outcomes']['H20']['ordinary']
                if z['buy_bar'] is None:continue
                i,j=z['buy_bar'],a['j'];end=int(np.searchsorted(t.minute,min(t.minute[i]+20,914),side='right')-1)
                fp=D.first_pass(t.minute,t.q[:,j,3],t.q[:,j,2],z['buy_price'],i,end)
                for m,k in fp['touch'].items():
                    if k is not None:touch_dates[str(m)].add(t.day)
                    if fp['before_stop'][m] and fp['missing']==0:complete_before[str(m)]+=1
        out[u]=dict(counts=count,dates_with_observed_ordinary_multiplier={m:len(d) for m,d in touch_dates.items()},
                    ordinary_complete_path_before_stop=complete_before,
                    full_morning_bar_days=morning,other_expiry_symbols=len(foreign),other_expiry_examples=sorted(foreign)[:5],
                    scope='Current-observation one-lot affordability at actual nearest ATM / at least one step ITM; no future fills, no directional forecast. Normalized historical lot/fees; quote age unverified.')
    Q.atomic(HERE/'feasibility.json',Q.clean(out))
    print('Instrument and complete-path audit complete; no new strategy scored',flush=True)


if __name__=='__main__':main()
