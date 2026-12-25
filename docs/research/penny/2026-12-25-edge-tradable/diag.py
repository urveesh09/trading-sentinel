import warnings,time; warnings.filterwarnings('ignore'); t0=time.time()
import numpy as np,pandas as pd, lightgbm as lgb
from exam import *
P=lambda **k:lgb.LGBMRegressor(n_estimators=300,learning_rate=.03,num_leaves=15,min_child_samples=400,subsample=.7,subsample_freq=1,colsample_bytree=.7,reg_lambda=10,random_state=k.get('s',7),n_jobs=4,verbose=-1)
Y=feats(panel(Market('yahoo'))); K=feats(panel(Market('prod'))); K=K[K.date>='2025-09-19']
def score(tr,te): 
    md=P().fit(tr[F],tr.night.clip(-.08,.08)); te=te.copy(); te['score']=md.predict(te[F]); te['k']='ML'; te['adj']=te.score; return te.sort_values(['si','score'],ascending=[True,False],kind='mergesort')
print('-- same settings, earlier split: train to 2022, score 2023-Jun 2025'); a=score(Y[Y.date<='2022-12-31'],Y[(Y.date>='2023-01-01')&(Y.date<='2025-06-30')]); show(run(a,2,5*CR),0,'LEARNED 2023-25')
q=score(Y[Y.date<='2025-06-30'],K); t=run(q,2,5*CR); show(t,0,'LEARNED 2025-26'); n=t.groupby('si').net.sum(); print('by night: t=%.1f'%(n.mean()/n.std()*len(n)**.5),'nights up',round((n>0).mean(),2))
x=t.merge(q[['si','ticker','close','open','high','low','nopen','night','ret','clv','rvol','gap0','night_mean','ret20','range_pct','score','prev_close']],on=['si','ticker']); x.to_pickle('ml_picks.pkl')
print('picks: price',x.close.describe()[['25%','50%','75%']].round(1).tolist(),'traded cr',(x.value/CR).describe()[['25%','50%','75%']].round(1).tolist()); print('medians vs pool',{c:(round(100*x[c].median(),2),round(100*K[c].median(),2)) for c in ('ret','clv','gap0','night_mean','ret20','range_pct')},'rvol',round(x.rvol.median(),2),round(K.rvol.median(),2))
print('open = previous close',(x.nopen==x.close).mean().round(3),'distinct stocks',x.ticker.nunique(),'top stocks',x.groupby('ticker').net.agg(['size','sum']).sort_values('sum',ascending=False).head(8).round(0).T.to_dict())
x['b']=pd.cut(x.ret,[-1,-.05,-.02,.02,.05,.1,.21]); print(x.groupby('b').agg(n=('net','size'),net=('net','sum'),night=('night',lambda s:100*s.mean())).round(2).to_string()); x['pb']=pd.cut(x.close,[0,10,20,35,60]); print(x.groupby('pb').agg(n=('net','size'),net=('net','sum'),night=('night',lambda s:100*s.mean())).round(2).to_string())
print('by month',t.groupby(t.date.str[:7]).net.sum().round(0).to_dict()); 
z=[run(score(Y[Y.date<='2025-06-30'],K) if False else q.assign(score=0),2,5*CR,'random',seed=i).net.sum() for i in range(3)]
el=pd.read_pickle('elig.pkl'); s=set(zip(el.date,el.ticker)); print('also an EDGE pick',np.mean([(a,b) in s for a,b in zip(x.date.astype(str),x.ticker)]).round(2)); print(round(time.time()-t0))
