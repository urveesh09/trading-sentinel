import pandas as pd, numpy as np; from book2 import *
e=pd.read_pickle('elig.pkl'); e['k']=e.kind.str[:2]; e=e.sort_values(['si','lr'],kind='mergesort') if 'lr' in e else e; N=0
show(run(e,3,honest=False),N,'today, as the paper books it'); show(run(e,3),N,'today, honest buy and sell')
for s in (3,2,1): show(run(e,s,5*CR),N,f'5cr+ list order, {s} tickets')
for rk in ('value','strength_value','night','ret'): show(run(e,2,5*CR,rk),N,f'5cr+ rank {rk}, 2')
for mv in (2,3,5,10,20,50): show(run(e,2,mv*CR,'value'),N,f'{mv}cr+ rank value, 2')
z=[run(e,2,5*CR,'random',seed=i).net.sum() for i in range(20)]; print('5cr+ random order 2 tickets: mean',round(np.mean(z)),'range',round(min(z)),round(max(z)))
for x in (.001,.0025): show(run(e,2,5*CR,'value',extra=x),N,f'5cr+ value, buy {x:.2%} dearer')
for b in (50000,100000,300000): show(run(e,2,5*CR,'value',bank=b),N,f'5cr+ value, wallet {b}')
show(run(e,2,5*CR,'value',kinds=['MO']),N,'5cr+ value, risers only')
